"""Python 3, no dependencies. Search rigid assemblies of uniform unit cubes.
Base centered at (0,0,0). Upper layers are drawn from a fixed 3 x 3 footprint.
Binary silhouettes discard depth. All touching faces are bonded.
"""
from itertools import product, combinations
base=(0,0,0)
cells=list(product(range(-1,2),range(-1,2),(1,2)))
def connected(shape):
    reached={base}
    todo=[base]
    while todo:
        p=todo.pop()
        for q in shape-reached:
            if sum(abs(a-b) for a,b in zip(p,q))==1:
                reached.add(q)
                todo.append(q)
    return reached==shape
def shadows(shape):
    return tuple(frozenset((p[i],p[j]) for p in shape)
                 for i,j in [(0,1),(0,2),(1,2)])
def measure(shape):
    return max(abs(sum(p[i] for p in shape)) for i in (0,1))
def search():
    checked=0
    for n in range(1,20):
        groups={}
        for upper in combinations(cells,n-1):
            checked+=1
            shape={base,*upper}
            if not connected(shape):continue
            d=2*measure(shape)-n
            if d==0:continue # edge balance is excluded
            pair=groups.setdefault(shadows(shape),[None,None])
            i=int(d>0)
            if pair[i] is None or abs(d)>abs(pair[i][0]):
                pair[i]=(d,shape)
        matches=[v for v in groups.values() if all(v)]
        if matches:
            print(checked,'subsets checked;',len(matches),'matching silhouette triples at size',n)
            return max(matches,key=lambda v:min(-v[0][0],v[1][0]))
if __name__=='__main__':
    (a,s),(b,t)=search()
    assert shadows(s)==shadows(t) and len(s)==len(t) and a<0<b
    for label,shape in [('Stands',s),('Tips',t)]:
        print(label,sorted(shape))
        print('Center of mass:',tuple(sum(p[i] for p in shape)/len(shape) for i in range(3)))
        print('Layers bottom to top, rows from y=1 down to -1')
        for y in (1,0,-1):
            print('   '.join(''.join('#' if (x,y,z) in shape else '.' for x in (-1,0,1)) for z in range(3)))
