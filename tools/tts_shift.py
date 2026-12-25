# tts_shift.py EP : after paragraphs were added or removed, give each kept line its old recording under its new number
import json,glob,os,shutil,sys
E=sys.argv[1]; D={}
for f in glob.glob(f'{E}/tts/text*.json'): D.update(json.load(open(f)))
by={t:p for p,t in D.items()}; N={}; os.makedirs(f'{E}/tts_n',exist_ok=True)
for l in open(f'{E}/script.txt'):
    p,_,t=l.rstrip('\n').split('|',2)
    if t in by: shutil.copy(f'{E}/tts/{by[t]}.wav',f'{E}/tts_n/{p}.wav'); N[p]=t
shutil.rmtree(f'{E}/tts'); os.rename(f'{E}/tts_n',f'{E}/tts'); json.dump(N,open(f'{E}/tts/text.json','w'),ensure_ascii=False); print('kept',len(N))
