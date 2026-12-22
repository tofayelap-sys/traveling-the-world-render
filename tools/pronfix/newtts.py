# corrected lines only, fitted to the old line's exact length: speed is searched so the new line is as long as the old one, the rest is silence
import sys,os,numpy as np,soundfile as sf,onnxruntime as ort
from kokoro_onnx import Kokoro; from fixes import G; from phon import build
so=ort.SessionOptions(); so.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('/home/user/sw/kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),'/home/user/sw/voices-v1.0.bin')
for n in map(int,sys.argv[1:]):
    S={l.split('|')[0]:l.rstrip('\n').split('|',2)[2] for l in open(f'/home/user/wt/e{n}/amz00{n}/script.txt') if l.startswith('P')}
    m=f'/home/user/mixw/amz00{n}'; os.makedirs(m+'/tts_new',exist_ok=True)
    for p,r in G[n].items():
        old,_=sf.read(f'{m}/tts_old/{p}.wav'); N=len(old); ph=build(k.tokenizer,S[p],r); best=None
        for sp in (.92,.90,.88,.86,.94,.96,.98,1.0):
            if best and sp>.92: break
            a,sr=k.create(ph,voice='am_michael',speed=sp,lang='en-us',is_phonemes=True)
            if len(a)<=N: best=(sp,a)
            elif best: break
        if not best: print(n,p,'TOO LONG'); continue
        sp,a=best; out=np.zeros(N,a.dtype); out[:len(a)]=a; sf.write(f'{m}/tts_new/{p}.wav',out,sr); print(n,p,'speed',sp,'len',round(N/sr,2),'pad',round((N-len(a))/sr,2),flush=True)
