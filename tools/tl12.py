import json,soundfile as sf
ep='ep12'; t=1.5; beats=[]
for l in open(f'{ep}/script.txt'):
    l=l.rstrip('\n')
    if l.startswith('P'):
        pid,meta,txt=l.split('|',2); d=sf.info(f'{ep}/tts/{pid}.wav').duration
        beats.append({'id':pid,'ch':int(meta.split()[0]),'start':round(t,3),'dur':round(d,3),'text':txt}); t+=d+0.75
    elif l.startswith('BREATH'):
        b=float(l.split('|')[1]); beats.append({'id':'BREATH','start':round(t,3),'dur':b}); t+=b
    elif l.startswith('#CH') and beats: t+=1.2
json.dump({'beats':beats,'total':round(t+3,2)},open(f'{ep}/timeline.json','w'),indent=1)
print('total',round(t+3,1),'min',round((t+3)/60,2))
