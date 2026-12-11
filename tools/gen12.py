import hashlib
n=0; out=open('script.txt','w'); words=0; ch=0
for l in open('master.txt'):
    l=l.rstrip('\n')
    if l.startswith('#CH'): ch+=1; out.write(f"#CH{ch}|{l.split('|',1)[1]}\n")
    elif l.startswith('P|'):
        n+=1; _,tags,t=l.split('|',2); words+=len(t.split()); out.write(f"P{n:03d}|{ch} {tags}|{t}\n")
    elif l.startswith('BREATH'): out.write(l+'\n')
print(n,'paras',words,'words')
