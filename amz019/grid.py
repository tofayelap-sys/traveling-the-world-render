# prints shot slots with the narration under each
import soundfile as sf
E='amz019';LEAD,GAP,SECGAP,TAIL=2.5,0.75,1.7,7.0
b=[];t=LEAD;prev=None
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    p,s,x=l.rstrip('\n').split('|',2)
    if prev and s!=prev: t+=SECGAP-GAP
    d=sf.info(f'{E}/tts/{p}.wav').duration; b.append((p,s,t,t+d,x)); t+=d+GAP; prev=s
T=t-GAP+TAIL; S=[]
for x in b:
    if not S or S[-1][0]!=x[1]: S.append([x[1],x[2]])
for i,s in enumerate(S): s[1]=0 if i==0 else s[1]-0.6
N=0
for i,s in enumerate(S):
    t1=S[i+1][1] if i+1<len(S) else T; sp=t1-s[1]; n=max(1,round(sp/6.5))
    while sp/n>8:n+=1
    while n>1 and sp/n<5:n-=1
    k=sp/n; print('##',s[0],round(s[1],1),n,round(k,2))
    for j in range(n):
        N+=1;a=s[1]+j*k;e=a+k;o=[]
        for p,_,u,v,x in b:
            if u<e and v>a:
                w=x.split(); L=len(w); o.append(' '.join(w[max(0,round((a-u)/(v-u)*L)):min(L,round((e-u)/(v-u)*L))]))
        print(N,' / '.join(o))
print('total',T)
