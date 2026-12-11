import sys,os,soundfile as sf,hashlib,shutil
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/sw/kokoro-v1.0.onnx','/home/user/sw/voices-v1.0.bin')
FIX=[('Bodélé','Boh-deh-LAY'),('Tambopata','Tahm-boh-PAH-tah'),('Electrophorus voltai','Electro-FOR-us VOLT-eye'),('Luciana Gatti','Loo-see-AH-nah GAH-tee'),('CALIPSO','Calypso'),('capybaras','capy-BAR-ahs'),('capybara','capy-BAR-ah'),('arapaima','ara-PIE-ma'),('agouti','a-GOO-tee'),('Morpho','MOR-foe'),('hyoid','HIGH-oid'),('Waorani','Wow-RAH-nee'),('bromeliads','bro-MEE-lee-ads')]
ep=sys.argv[1]; os.makedirs(f'{ep}/tts',exist_ok=True); os.makedirs(f'{ep}/ttsh',exist_ok=True)
for l in open(f'{ep}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,t=l.rstrip('\n').split('|',2); h=f'{ep}/ttsh/{hashlib.md5(t.encode()).hexdigest()}.wav'
    if not os.path.exists(h):
        s=t
        for a,b in FIX: s=s.replace(a,b)
        a,sr=k.create(s,voice='am_michael',speed=0.92,lang='en-us'); sf.write(h,a,sr); print(pid,round(len(a)/sr,1),flush=True)
    shutil.copy(h,f'{ep}/tts/{pid}.wav')
print('TTS_DONE')
