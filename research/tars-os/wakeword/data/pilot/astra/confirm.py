"""Fresh regression checks for audit artifacts. Run after replay.py and compare.py."""
from clips import *
from spot import OwnerSpotter, decode
import json
from hashlib import sha256
det=OwnerSpotter()
old=np.load(here/'padded.npz')
assert old['keys'][0]=='hey_tars_matched_acav'
for tag,n,expected in [('piper',100,[100,100,100]),('conf',39,[37,34,34]),('real',6,[6,6,6]),('libri',120,[4,3,1]),('libri_more',80,[5,3,1])]:
    z=[old[f][:,0] for f in old if f.startswith(tag+'/')]
    actual=[sum(int(np.any(np.lib.stride_tricks.sliding_window_view(v,t).min(-1)>=.5)) for v in z) for t in [1,2,3]]
    assert len(z)==n and actual==expected
    print('pilot',tag,n,'one, two, three frame hits',actual)
s=np.load(here/'room_scores.npy')[:,0]
assert np.array_equal(np.where(s>=.5)[0],[24,25])
print('pilot room',s[24:26],'remaining max after 5',s[63:].max())
assert abs(s[25]-.80057)<.000005
assert det.events(room)==[2.25] and not det.events(room[40000:])
q=room[119*sr:124*sr]
def run(x):
    padded=np.r_[q[:sr],x,q[-sr:]]
    return det.events(padded)
for pattern,skip,n in [('pilot/pos_exact/*.wav',500,100),('pilot/confusers/*.wav',0,39),('pilot/neg_tars/*.wav',0,30),('neg_libri/*.flac',0,400),('neg_speech/*.wav',7,3)]:
    fs=files(pattern)[skip:]
    assert len(fs)==n
    fires=sum(bool(run(decode(f))) for f in fs)
    print('owner prototype',pattern,n,'isolated with real quiet before and after, fired',fires,flush=True)
    assert fires==0
hits=[det.events(x,1280) for x in real[24:]]
assert all(len(x)==1 for x in hits)
print('owner heldout frame ends',hits)
for x in real[24:]:
    a,b=parts(x)
    assert run(np.r_[a,b]) and not any(run(y) for y in [a,b,np.r_[b,a],np.r_[a,b][::-1],x[:26400],x[54400:]])
print('owner recombinations: positive Hey_i+TARS_j, negative TARS_i+Hey_j')
for swap in (False,True):
    print('swapped',swap,'fire',sum(bool(run(np.r_[parts(x)[int(swap)],parts(y)[int(not swap)]])) for i,x in enumerate(real[24:]) for j,y in enumerate(real[24:]) if i!=j),'/30')
# Same protocol as the original evaluation, but only real ambient from a time block excluded from learning.
assert not det.events(room[110*sr:])
print('unseen contiguous room block, s',len(room[110*sr:])/sr)
print('all clear; one-sided 95% CI illustrations, six successes',.05**(1/6),'zero events 177.447s per-hour upper',-np.log(.05)*3600/(len(room)/sr-2.5),'zero-event hours for .1/h',-np.log(.05)/.1)
print('prototype bytes', (here/'spot.npz').stat().st_size)
