# pron.tsv respellings must be ALL LOWERCASE (capital syllables are read out as letters). Optional 3rd column = exact IPA used in place of the respelling.
# tts_ep.py EP VOICE SPEED : Kokoro TTS for every P line of EP/script.txt, with pronunciation fixes from EP/pron.tsv (word<TAB>respelling)
import sys,os,soundfile as sf
from kokoro_onnx import Kokoro
ep,voice,sp=sys.argv[1],sys.argv[2],float(sys.argv[3])
FIX=[l.rstrip('\n').split('\t') for l in open(f'{ep}/pron.tsv')] if os.path.exists(f'{ep}/pron.tsv') else []
k=Kokoro(os.environ.get('KOKORO','/home/user/sw')+'/kokoro-v1.0.onnx',os.environ.get('KOKORO','/home/user/sw')+'/voices-v1.0.bin')
os.makedirs(f'{ep}/tts',exist_ok=True)
for l in open(f'{ep}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,t=l.rstrip('\n').split('|',2); out=f'{ep}/tts/{pid}.wav'
    if os.path.exists(out): continue
    ipa=[]
    for f in FIX:
        assert f[1]==f[1].lower(), f'capitals in pron.tsv: {f}'
        for w in {f[0],f[0][0].upper()+f[0][1:]}:
            if w in t:
                t=t.replace(w,f[1])
                if len(f)>2: ipa.append((f[1],f[2]))
    if ipa:
        ph=k.tokenizer.phonemize(t,'en-us')
        for w,i in ipa:
            p=k.tokenizer.phonemize(w,'en-us'); assert p in ph,(pid,w,p,ph); ph=ph.replace(p,i)
        a,sr=k.create(ph,voice=voice,speed=sp,lang='en-us',is_phonemes=True)
    else: a,sr=k.create(t,voice=voice,speed=sp,lang='en-us')
    sf.write(out,a,sr); print(pid,round(len(a)/sr,1),flush=True)
