set -e; E=amz018
python3 $E/build_plan18.py; python3 tools/plan_amz.py $E | tail -15; python3 $E/mkbeds.py; python3 tools/sfx_match.py $E
python3 - <<'P'
import json
J=json.load(open('amz018/edl_all.json'))['shots']; s=[l.split()[1] for l in open('amz018/slots.txt')]
c={l.split()[0]:l.split()[1].split('_')[0] for l in open('amz018/candidates.txt')}
print('shots',len(J),'dur',min(x['dur'] for x in J),max(x['dur'] for x in J)); print('order mismatch',[(n+1,k,c[x['id']]) for n,(k,x) in enumerate(zip(s,J)) if k!=c[x['id']]]); print('no note',[c[x['id']] for x in J if not x.get('note')])
P
python3 tools/mix_long.py $E | tail -14
ffmpeg -v error -y -i $E/audio_mix.wav -c:a aac -b:a 192k $E/audio_full.m4a
