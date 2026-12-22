import re
c={}
for l in open('amz017/beds.txt'):
    a=l.split()
    for k in a[1:]: c[k]=a[0]
out=[]
for l in open('amz017/candidates.txt'):
    i,k=l.split(); b=k.split('_')[0]
    out.append(f"{i}\t{c[b]}")
open('amz017/bed_overrides.tsv','w').write('\n'.join(out)+'\n')
