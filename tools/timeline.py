import json,sys,soundfile as sf
ep=sys.argv[1]; t=1.2; beats=[]
for l in open(f'{ep}/script.txt'):
    l=l.rstrip('\n')
    if l.startswith('P'):
        pid,sec,txt=l.split('|',2); d=sf.info(f'{ep}/tts/{pid}.wav').duration
        beats.append({'id':pid,'sec':sec.split()[0],'start':round(t,3),'dur':round(d,3),'text':txt}); t+=d+0.7
    elif l.startswith('BREATH'):
        b=float(l.split('|')[1]); beats.append({'id':'BREATH','sec':'','start':round(t,3),'dur':b}); t+=b
json.dump({'beats':beats,'total':round(t+1.5,2)},open(f'{ep}/timeline.json','w'),indent=1)
print('total',round(t+1.5,1))
for b in beats:
    if b['id'] in('P01','P05','P10','P16','P21','P26','P30','P35','P38'): print(b['id'],b['sec'],round(b['start'],1))
