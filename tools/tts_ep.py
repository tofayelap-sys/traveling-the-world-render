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
    for a,b in FIX: t=t.replace(a,b)
    a,sr=k.create(t,voice=voice,speed=sp,lang='en-us'); sf.write(out,a,sr); print(pid,round(len(a)/sr,1),flush=True)
