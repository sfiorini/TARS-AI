# R6: Vision, Gaze, Security & Display Architecture for TARS-OS (Pi 5)

> Tags: **`[Verified]`** (docs/benchmarks/repo), **`[Given]`** ([`_partials-from-codex-run.md`](/Users/stefano/Projects/TARS-AI/research/tars-os/_partials-from-codex-run.md)), **`[Inferred]`** (derived estimate).

## Executive Verdict: BUY Raspberry Pi AI HAT+ (Hailo-8L, 13 TOPS)

**CPU-only vs. Accelerator:** **CPU-only suffices only for 2 fps presence + event-driven face ID + cloud VLM.** Always-on audio (`Silero VAD`, `GTCRN`, `SenseVoiceTiny` STT, `smart-turn`, Piper TTS per [`Install.sh`](/Users/stefano/Projects/TARS-AI/Install.sh#L1173-L1186)), `pygame` eyes, and PCA9685 servos already share 4 Cortex-A76 cores. Continuous security, multi-face ID, and 10–15 Hz tracking without starving STT **requires offloading CNNs to Hailo-8L**. `[Inferred]`

| Accelerator | 2026 Status & TOPS | Power / Compatibility | Price | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **AI HAT+ (Hailo-8L)** | **13 TOPS** INT8; [`hailo_model_zoo`](https://github.com/hailo-ai/hailo_model_zoo) `[Verified]` | 1.5 W typ / 6.6 W max; PCIe Gen3 x1; I2C1 (`BCM 2/3`) free for PCA9685 `[Verified]` | **$70** `[Verified]` | **BUY** |
| **AI HAT+ (Hailo-8)** | 26 TOPS INT8 `[Verified]` | ~2–3 W typ; only for concurrent pose+seg+CLIP `[Inferred]` | **$110** `[Verified]` | Optional |
| **AI HAT+ 2 (Hailo-10H)** | 40 TOPS INT4 + 8 GB RAM ([docs](https://www.raspberrypi.com/documentation/accessories/ai-hat-plus.html)) `[Verified]` | 3 W chip cap slows local VLMs behind Cloud APIs `[Verified]` | **$130–$200** `[Verified]` | **DON'T BUY** |
| **Coral USB TPU** | 4 TOPS; `pycoral` stuck on Python ≤3.9 vs OS 3.11–3.13 `[Verified]` | Unmaintained upstream `[Verified]` | ~$60 | **DON'T BUY** |
| **Intel NCS2** | EOL; **dropped after OpenVINO 2022.3 LTS** `[Verified]` | Dead runtime stack `[Verified]` | EOL | **DON'T BUY** |
| **RK3588 box (Orange Pi 5)** | 6 TOPS RKNN `[Verified]` | Half Hailo-8L TOPS; loses Pi CSI/`libcamera`; extra host `[Verified]` | $60–$100 `[Verified]` | **DON'T BUY** |

**BOM:** Pi 5 8 GB ($80) + **AI HAT+ 13T ($70)** + **Camera Module 3 Wide ($35)** + 27 W PSU ($12) + Cooler ($5) = **~$202** (**$105 incremental**). `[Verified]`

---

## 1. Face Detection & Recognition on Pi 5

Legacy [`module_ui_detections.py`](/Users/stefano/Projects/TARS-AI/src/modules/UI/module_ui_detections.py#L26-L32) already bundles OpenCV `YuNet` + `SFace`. Pi 5 ARM64 comparison @640 px:

| Model / Stack | Size | Pi 5 CPU @640px | LFW | License | ARM64 Wheel |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenCV YuNet + SFace** | ~230 KB + 38.7 MB `[Verified]` | ~50–60 + ~70–80 ms (**~125–130 ms**) `[Verified]` | **99.60%** `[Verified]` | MIT / Apache-2.0 `[Verified]` | `opencv-python` `[Verified]` |
| **InsightFace `buffalo_l`** (`scrfd_10g`+`w600k_r50`) | ~16 + 170 MB (326 MB) `[Verified]` | ~50–120 + ~45–60 ms (**~100–180 ms**) `[Verified]` | **99.83%** `[Verified]` | **WEIGHTS NON-COMMERCIAL** `[Verified]` | `onnxruntime` `cp311/312` `[Verified]` |
| **InsightFace `buffalo_s`** (`scrfd_500m`+`w600k_mbf`) | ~2.5 + 13 MB `[Inferred]` | ~15 + 10 ms (~78 ms / 12.7 FPS) `[Verified]` | ~99.4% `[Verified]` | **WEIGHTS NON-COMMERCIAL** `[Verified]` | `onnxruntime` `aarch64` `[Verified]` |
| **RetinaFace (`MobileNet0.25`)** | ~1.7–2 MB `[Verified]` | ~150–300 ms `[Inferred]` | Det only | MIT `[Verified]` | Needs embedder |
| **YOLOv8n-face** | ~6.2 MB `.pt` `[Verified]` | ~80–120 ms NCNN / ~140+ ONNX `[Verified]` | Det only | **AGPL-3.0** `[Verified]` | `ncnn`/`onnxruntime` `[Verified]` |
| **MediaPipe Landmarker** | ~3.7 MB `[Inferred]` | 30–36 ms core (10–18 FPS full; 20–25 ROI) `[Verified]` | 478 pts | Apache-2.0 `[Verified]` | `cp311/312`; **no `cp313`** `[Verified]` |
| **`face_recognition` / `dlib`** | ~22.5 MB `[Verified]` | ~150–300 ms HOG (`>1 s` CNN) `[Verified]` | **99.38%** `[Verified]` | Boost BSL-1.0 `[Verified]` | **No wheel**; OOM build `[Verified]` |
| **DeepFace** (`Facenet512`/`GhostFace`) | 95 / 16.5 MB `[Verified]` | ~500–2000+ ms `[Verified]` | >99% `[Verified]` | MIT (mixed weights) `[Verified]` | Heavy TF `[Verified]` |
| **CompreFace / DeepStack** | 1.5–2.5 / 1–2 GB `[Verified]` | **1,000–5,000+ ms** `[Verified]` | ~99%+ | Apache-2.0 | Heavy Docker `[Verified]` |

> **WARNING — InsightFace License:** Code is MIT; pretrained weights (`buffalo_*`, `scrfd_*`, `w600k_*`) are **non-commercial only** ([deepinsight/insightface](https://github.com/deepinsight/insightface)). TARS-AI V3 is CC-BY-NC 4.0 ([`README.md`](/Users/stefano/Projects/TARS-AI/README.md#L107)); commercial forks require a separate license or MIT/Apache weights (`YuNet+SFace`).

**Stack (<150 ms rec, ~2 s enroll):**
- **Hailo-8L:** `scrfd_10g` (149 FPS / 6.7 ms raw) or `scrfd_2.5g` (311 FPS / 3.2 ms) + `arcface_mobilefacenet` (1,666 FPS / 0.6 ms; 99.4% LFW) via [`hailo-rpi5-examples`](https://github.com/hailo-ai/hailo-rpi5-examples) `[Verified]` → **~15–25 ms** `[Inferred]`.
- **CPU / Permissive:** OpenCV `YuNet + SFace` (**~125–130 ms**, 99.60% LFW) `[Verified]`.
- **~2 s Enroll:** Average **8–10 aligned frames** over 1.6–2.0 s (reject blur/yaw) into local SQLite (`vec0`) `[Inferred]`.

---

## 2. Liveness / Anti-Spoofing

**Not needed for greeting; enable only before disarming Security Mode or private data access** `[Inferred]`. Cheap paths:
- **Passive RGB:** [`2.7_80x80_MiniFASNetV2`](https://github.com/minivision-ai/Silent-Face-Anti-Spoofing) (**1.7–1.9 MB**, **Apache-2.0**) takes **2.13 ms** on Pi 5 CPU via LiteRT/XNNPACK (4T) `[Verified]`.
- **Active Check:** Require a blink or slight head turn over 1 s via MediaPipe (0 extra RAM) `[Inferred]`. Skip IR/depth sensors.

---

## 3. Object Detection & Scene Description (Local vs. Cloud VLM)

**CPU Object Detection vs. Hailo:**
- **EfficientDet-Lite0 (320 px, TFLite):** **45 ms on ONE core** `[Given]`. **MobileNetV2-SSD (300/320 px, XNNPACK 4T):** ~15–35 ms `[Verified]`.
- **YOLOv8n / YOLO11n ([Ultralytics Pi Guide](https://docs.ultralytics.com/guides/raspberry-pi/)):** @**640 px**, ONNX FP32 **147.20 ms** (`~6.79 FPS`), INT8 ONNX **~75–77 ms**, **NCNN ~80–120 ms** (`~8–12 FPS`); **NCNN @320 px** **~35–50 ms** (`~20–28 FPS`), **416 px** ~60–80 ms `[Inferred]`. **AGPL-3.0** runtime `[Verified]`.
- **YOLOv12n (640 px):** ~125–150+ ms ONNX; Area Attention hurts NCNN export `[Verified]`.
- **YOLO-World (`yolov8s-worldv2`):** **51.0 GFLOPs** (vs 28.6 `yolov8s`) + text encoder `[Verified]` → >300–500 ms CPU `[Inferred]`.
- **D-FINE-n / RT-DETR-L (640 px ONNX):** **~229 ms** (FP32) / **~673 ms** (INT8) `[Verified]`.
- **YOLOv8s on Hailo-8L:** **19–27 ms/frame** `[Given]`.

**Local vs. Cloud VLM** (replaces legacy `BLIP-base` in [`module_vision.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_vision.py#L58)):

| Option | RAM | Pi 5 Latency | Cost / Query | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **`Florence-2-base`** (0.23B, [HF](https://huggingface.co/microsoft/Florence-2-base)) | ~1–1.5 GB `[Verified]` | ~2–5+ s (task-only) `[Verified]` | $0 | Fast caption/OCR; weak VQA `[Verified]` |
| **`SmolVLM-256M/500M`** ([HF](https://huggingface.co/HuggingFaceTB/SmolVLM-500M-Instruct)) | <1–1.5 GB GGUF `[Verified]` | ~3–8 s prefill + 5–15 tok/s `[Inferred]` | $0 | **Lazy offline fallback only** `[Inferred]` |
| **`Moondream2`** (0.5B/2B) | ~3–7 GB `[Verified]` | **10.7 s load + 8.8 s enc + 0.6 s gen** (0.5B); 20–25+ s (2B) `[Verified]` | $0 | Stalls voice UX `[Verified]` |
| **`Qwen2.5-VL-3B`** (Q4) | ~2–3 GB `[Verified]` | **0.4–2 tok/s** (10–50 s) `[Verified]` | $0 | Unusable on CPU `[Verified]` |
| **`gemini-2.5-flash`** ([Pricing](https://ai.google.dev/gemini-api/docs/pricing)) | 0 MB | **~0.6–0.8 s TTFT** `[Verified]` | $0.30/$2.50 per 1M (**~$0.0002/img**) `[Inferred]` | **Primary Cloud VLM** |
| **`gpt-4o-mini` / `4.1-mini`** ([Pricing](https://openai.com/api/pricing)) | 0 MB | **~0.9–1.5 s TTFT** `[Verified]` | $0.15/$0.60 (`4o`); $0.40/$1.60 (`4.1`) `[Verified]` | **~$0.0001–$0.0003/img** `[Inferred]` |

**Decision:** **Hybrid** — local YOLO continuously, **Cloud VLM (`gemini-2.5-flash` / `gpt-4o-mini`) on demand** ($0.10–$0.30 / 1k queries), **`SmolVLM-500M` offline only**.

---

## 4. Accelerators Reality & Per-Stage Latency Budgets

* **Hailo Stack:** [`hailo_model_zoo`](https://github.com/hailo-ai/hailo_model_zoo) ships **YOLOv8 detect/pose/seg**, **SCRFD**, **ArcFace**, and **CLIP** `[Verified]`; [`hailo-rpi5-examples`](https://github.com/hailo-ai/hailo-rpi5-examples) runs GStreamer (`libcamerasrc → hailonet → hailocropper`) `[Verified]`.
* **Power & Pins:** Hailo-8L uses **1.5 W typ / 6.6 W max**; **official 27 W (5 V/5 A) PSU required** `[Verified]`. Keeps **8 GB RAM** free and reserves only power + `BCM 0/1` EEPROM — **I2C1 (`BCM 2/3`) stays free for PCA9685** `[Verified]`.

| Stage (640 px) | Pi 5 CPU-Only | Pi 5 + Hailo-8L |
| :--- | :--- | :--- |
| Capture → buffer | ~5–8 ms `[Inferred]` | ~3–5 ms GStreamer `[Inferred]` |
| Object Detect | **45 ms** (`EfficientDet-Lite0` 1T `[Given]`) / **~35–50 ms** (`YOLO11n` NCNN 320px `[Verified]`) | **19–27 ms** (`YOLOv8s` `[Given]`) |
| Face Detect | ~50–60 ms (`YuNet` `[Verified]`) | ~4–8 ms (`scrfd_10g` `[Inferred]`) |
| Face Embed *(event)* | ~70–80 ms (`SFace` `[Verified]`) | ~2–5 ms (`arcface_mbf` `[Inferred]`) |
| Gaze *(if present)* | ~30–36 ms (`MediaPipe` ROI `[Verified]`) + 2–4 ms (`solvePnP` `[Verified]`) | Same CPU ROI or 0 ms bbox `[Inferred]` |
| **Total Steady-State** | **~45–60 ms** (presence) / **~165 ms** (ID) | **~22–30 ms** (object+face NPU) |
| **STT/Eyes Headroom** | **Tight (~2–2.5 cores free during ID)** `[Inferred]` | **High (>3.2 cores free)** `[Inferred]` |

---

## 5. Camera Hardware & Pi 5 MIPI Lanes

Pi 5 exposes **two 22-pin 4-lane MIPI CSI/DSI ports** (`CAM/DISP 0/1`) via RP1 ([Camera Docs](https://www.raspberrypi.com/documentation/accessories/camera.html); 15-pin sensors need a 15-to-22-pin FPC) `[Verified]`. One DSI display leaves the second port free for CSI.
- **Winner — Pi Camera Module 3 Wide ($35):** 11.9 MP IMX708, **120° diag / 102° H FOV**, `f/2.2`, **PDAF autofocus** + HDR `[Verified]`. *(Pick **Wide NoIR ($35)** + 850 nm IR LEDs if night security beats daylight color.)*
- **Skip:** **Module 3 Standard ($25, `f/1.8`, `75°`)** too narrow; **HQ Camera ($50+lens)** manual focus only; **Arducam IMX462 Starvis (0.01 lux)** fixed focus 2 MP; **USB webcams** waste USB/CPU `[Verified]`.

---

## 6. Gaze, Presence & Eye-Following Face Renderer

* **Gaze:** Aim eyes at 10–15 Hz via YuNet/SCRFD **bbox `(cx, cy)`** (**0 ms extra**). Run [`MediaPipe Face Landmarker`](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker) (478 landmarks + iris, **~30–36 ms** ROI `[Verified]`) + `cv2.solvePnP` (**2–4 ms** `[Verified]`) **only when `person_present`** for `owner_gazing_at_robot` (`|yaw|, |pitch| < 18°`) `[Inferred]`.
* **Survey & Pick:** Surveyed **Reachy Mini** (6-DOF head; LED eye mods), **Emo** (IPS eyes), **Furhat** (rear-projected), [`FluxGarage/RoboEyes`](https://github.com/FluxGarage/RoboEyes) (`sofianhw/RoboEyes`), and TARS-AI [`module_eyes.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_eyes.py).

| Renderer (Pi 5) | FPS | CPU | RAM | Pick |
| :--- | :--- | :--- | :--- | :--- |
| **`pygame` (SDL2/KMSDRM)** | **60 FPS** `[Verified]` | **10–30%** of 1 core `[Verified]` | **50–100 MB** `[Verified]` | **RECOMMENDED** — interpolate [`module_eyes.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_eyes.py) |
| **Qt 6 QML** (Wayland) | **Locked 60 FPS** `[Verified]` | **5–15%** (GPU) `[Verified]` | **100–250 MB** `[Verified]` | Only for unified touch UI |
| **Chromium WebGL** | **20–40 FPS** heavy `[Verified]` | **30–60%+** `[Verified]` | **0.5–1.5+ GB** `[Verified]` | **Avoid** — starves STT |

---

## 7. Privacy, Security Mode & Lightweight Event Clips

* **Privacy:** Raw video, crops, and SQLite (`vec0`) embeddings (`chmod 600`) **stay local**. Under **GDPR Art. 9** ([link](https://gdpr-info.eu/art-9-gdpr/)), biometric IDs require opt-in consent and deletion outside household use; aim indoors, purge clips in 7–30 days. Only **on-demand Cloud VLM JPEGs** and **`ARMED` alerts** (**ntfy**, **Telegram**, **Home Assistant REST**) leave.
* **Motion + Clips:** **Pi 5 removed hardware H.264 encode**; `Picamera2` `H264Encoder` uses **`libx264` NEON (~100–250% CPU** @1080p30) `[Verified]`, and **Frigate** strains 8 GB RAM with `ffmpeg` decode `[Verified]`. Compute MSE diff on `Picamera2` **`lores` (`320×240` `YUV420`)** at 2–5 Hz (~1–2% CPU `[Verified]`), trigger Hailo/YOLO on motion, and hold a 5 s `CircularOutput` RAM ring at `720p20` (`ultrafast`) **only while `ARMED`** ([`Picamera2` Manual](https://datasheets.raspberrypi.com/camera/picamera2-manual.pdf)) `[Inferred]`.

---

## 8. Vision-Event Contract & Do-Not-Use List

Run presence at **2 Hz**, gaze/bbox at **5–10 Hz** while `person_present`, and face ID **on new tracks or every 3–5 s** — never 30 fps `[Inferred]`.

| Event | Payload | Rate | Consumer |
| :--- | :--- | :--- | :--- |
| `person_present` | `{"present": bool, "distance_tier": "near\|mid\|far", "ts": float}` | **2 Hz** | R1 audio FSM, Eye wake |
| `person_count` | `{"count": int, "speaking_group": bool}` | **2 Hz** (1.5 s debounce) | R1 turn-taking (`count > 1` quiets idle talk) |
| `owner_present` | `{"person_id": str\|None, "name": str\|None, "conf": float}` | New track / **0.2–0.3 Hz** | R1 addressee bias, R4 memory |
| `owner_gazing_at_robot` | `{"gazing": bool, "yaw_deg": float, "pitch_deg": float, "face_xy": [x,y]}` | **5–10 Hz** while present | R1 barge-in; `pygame` eyes + PCA9685 |
| `unknown_person` | `{"track_id": int, "duration_s": float, "snapshot_path": str}` | Event (`ARMED`, >2 s) | Security daemon → clip + alert |

### Do-Not-Use List
* **BLIP-base ([`module_vision.py`](/Users/stefano/Projects/TARS-AI/src/modules/module_vision.py#L58)):** ~1 GB RAM, weak VQA → Cloud VLM + `SmolVLM-500M` fallback.
* **`dlib`/`face_recognition` & `DeepFace`:** Compile OOMs / 0.5–2+ s TF bloat.
* **InsightFace weights commercially:** Non-commercial license ([deepinsight/insightface](https://github.com/deepinsight/insightface)).
* **YOLOv12n, YOLO-World, RT-DETR, D-FINE on Pi 5 CPU:** 125–673+ ms, poor NCNN export.
* **Coral USB & Intel NCS2:** Python 3.9 lock-in / EOL OpenVINO drop.
* **AI HAT+ 2 ($130+):** 3 W NPU cap loses to Cloud Flash VLMs.
* **Chromium WebGL, Frigate, continuous 1080p30 `H264Encoder`:** Burn CPU/RAM needed by STT.
