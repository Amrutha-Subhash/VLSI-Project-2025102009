import sys,collections
def canon(p):
    devs=collections.Counter(); 
    for l in open(p):
        w=l.split()
        if not w or w[0][0] in '*.' : 
            if w and w[0].lower().startswith(('.subckt','.ends')): devs[' '.join(w)]+=1
            continue
        k=w[0][0].upper()
        if k=='C':
            n=sorted(w[1:3]); devs['C %s %s %s'%(n[0],n[1],w[3])]+=1
        else: devs[k+' '+' '.join(w[1:])]+=1
    return devs
a,b=canon(sys.argv[1]),canon(sys.argv[2])
print('SAME' if a==b else 'DIFF %d/%d'%(sum((a-b).values()),sum((b-a).values())), sum(a.values()), sys.argv[1].split('/')[-1])
