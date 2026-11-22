"""Template-mode detect must compare like with like.

Templates are MFCC of the VAD-*trimmed* utterance (see _record_template),
so the trailing 1 s window must be trimmed the same way before feature
extraction. A raw noise-padded window CMVN-normalizes over noise frames and
cosine-scores ~0 against the speech-only templates, which made template-mode
detection unable to ever cross the threshold (silent no-detect, no errors).
"""
import time

import numpy as np

from modules.module_atomik import WakeWordSystem


def _speech(sr=16000, dur=0.75, amp=0.12, seed=0):
    """Speech-like two-syllable utterance with rms ~0.03 (mic recording level)."""
    t = np.arange(int(sr * dur)) / sr
    f0 = 120 + 40 * np.sin(2 * np.pi * 3 * t)
    sig = np.zeros_like(t)
    for h in range(1, 8):
        sig += (1.0 / h ** 1.2) * np.sin(2 * np.pi * (f0 * h + 200 * np.sin(2 * np.pi * 5 * t)) * t)
    env = (np.exp(-((t - 0.15) ** 2) / (2 * 0.06 ** 2))
           + 0.9 * np.exp(-((t - 0.55) ** 2) / (2 * 0.08 ** 2)))
    sig = sig * env
    return (sig / max(np.max(np.abs(sig)), 1e-9) * amp).astype(np.float32)


def _trained_detector(threshold=0.35):
    """Detector with templates built exactly like _record_template does."""
    det = WakeWordSystem("hey tars", 16000, threshold=threshold, mode="template", augment_data=True)
    word = _speech()
    trimmed = det.vad.trim_silence(word)
    det.templates.append(det.mfcc_extractor.extract_mfcc(trimmed))
    for aug in det.augment_audio(word)[1:]:
        m = det.mfcc_extractor.extract_mfcc(aug)
        if m is not None:
            det.templates.append(m)
    return det, word


def _feed(det, stream, monkeypatch, block=93):
    """Push a 16 kHz stream through the chunk-deque buffer like the RT callback.

    The clock is faked and advances with samples fed, so the cooldown /
    check-interval gates behave like they do on a live RT thread (and like
    they do on the Pi, where monotonic() is not near zero).
    """
    det.check_interval = 0.0  # every chunk is a full check
    clock = {"t": 1000.0}
    monkeypatch.setattr(time, "monotonic", lambda: clock["t"])
    for i in range(0, len(stream) - block, block):
        det.buffer.append(np.asarray(stream[i:i + block], dtype=np.float32))
        det._buffered_samples += block
        clock["t"] += block / 16000.0
        detected, score = det.detect()
        if detected:
            return True, score
    return False, 0.0


def test_template_detect_fires_on_trained_word_in_noise(monkeypatch):
    """The exact utterance used for training, embedded in background noise,
    must be detected (regression: raw-window MFCC scored ~0, never firing)."""
    det, word = _trained_detector(threshold=0.35)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 0.0023, 8000).astype(np.float32)
    stream = np.concatenate([noise, word, noise])
    detected, score = _feed(det, stream, monkeypatch)
    assert detected, "never detected own trained utterance"
    assert score >= det.threshold


def test_template_detect_ignores_pure_noise(monkeypatch):
    """Background noise alone must not trigger detection."""
    det, _ = _trained_detector(threshold=0.35)
    rng = np.random.default_rng(11)
    stream = rng.normal(0, 0.0023, 32000).astype(np.float32)
    detected, _ = _feed(det, stream, monkeypatch)
    assert not detected
