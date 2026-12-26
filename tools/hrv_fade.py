# hrv_fade.py EP : fade the mix out/in at every chapter start, so each chapter stands alone as its own video
import soundfile as sf,json,numpy as np,sys,glob
E=sys.argv[1]; f=sf.SoundFile(f'{E}/audio_mix.wav','r+'); sr=f.samplerate; n=3*sr; m=int(.8*sr)
for k in range(2,len(glob.glob(f'{E}/edl_ch*.json'))+1):
    i=int(json.load(open(f'{E}/edl_ch{k}.json'))['a0']*sr)
    f.seek(i-n); a=f.read(n,dtype='float32'); a*=np.linspace(1,0,n,dtype='float32')[:,None]; f.seek(i-n); f.write(a)
    f.seek(i); a=f.read(m,dtype='float32'); a*=np.linspace(0,1,m,dtype='float32')[:,None]; f.seek(i); f.write(a)
f.close()
