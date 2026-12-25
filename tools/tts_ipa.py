# tts_ipa.py EP VOICE SPEED [IDS] : Kokoro TTS for every P line of EP/script.txt; names in EP/ipa.tsv (word<TAB>IPA) are spoken from their phonemes.
# A line is made again when its text changed (EP/tts/text.json keeps what was spoken).
import sys,os,re,json,soundfile as sf
from kokoro_onnx import Kokoro
ep,voice,sp=sys.argv[1],sys.argv[2],float(sys.argv[3])
IPA=dict(l.rstrip('\n').split('\t') for l in open(f'{ep}/ipa.tsv'))
RX=re.compile(r'(?<![\w])('+'|'.join(map(re.escape,sorted(IPA,key=len,reverse=True)))+r')(?![\w])')
H=os.environ.get('KOKORO','/home/user/sw'); k=Kokoro(H+'/kokoro-v1.0.onnx',H+'/voices-v1.0.bin'); T=k.tokenizer
def ph(t):
    o=''
    for i,c in enumerate(RX.split(t)):
        if i%2: o=o.rstrip()+(' ' if o else '')+IPA[c]
        elif c.strip():
            p=T.phonemize(c.strip(),'en-us')
            if c[0].isspace() and o: p=' '+p
            o+=p
    return o
os.makedirs(f'{ep}/tts',exist_ok=True); J=f'{ep}/tts/text.json'; D=json.load(open(J)) if os.path.exists(J) else {}
W=int(os.environ.get('W','0')); N=int(os.environ.get('N','1'))
if N>1: J=f'{ep}/tts/text{W}.json'
for n,l in enumerate(x for x in open(f'{ep}/script.txt') if x.startswith('P')):
    pid,sec,t=l.rstrip('\n').split('|',2); out=f'{ep}/tts/{pid}.wav'
    if n%N!=W or (os.path.exists(out) and D.get(pid)==t): continue
    a,sr=k.create(ph(t),voice=voice,speed=sp,lang='en-us',is_phonemes=True); sf.write(out,a,sr); D[pid]=t; json.dump(D,open(J,'w'),ensure_ascii=False); print(pid,round(len(a)/sr,1),flush=True)
