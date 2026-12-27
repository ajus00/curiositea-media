"""k06, the houses on the map. two steps around lib/mapplan.py:
  python3 lib/mapcheck.py sizes   -> tex/houses.npy: half width, back, front and height of the eight house types (input for mapplan.py)
  python3 lib/mapcheck.py check   -> exact test of the real shapes in every frame (house against house, house against church);
                                     shifts start times a little until nothing touches, then writes tex/mapplan.json"""
import sys,json; sys.path[:0]=['/home/claude/work/r2/lib','/home/claude/work/r2']; import numpy as np
R='/home/claude/work/r2/tex/'
def sizes():
    from kiruna import house
    rng=np.random.default_rng(12); W=[]
    for i in range(8):   # same numbers as in kiruna.k06
        o=house(rng.uniform(82,104),rng.uniform(62,72),42,i%6,i%3,0,1+(i%3==0),i,chim=True,porch=True); v=np.array([p.co[:] for p in o.data.vertices]); W.append((max(-v[:,0].min(),v[:,0].max()),v[:,1].max(),-v[:,1].min(),v[:,2].max()))
    np.save(R+'houses.npy',np.array(W))
def check():
    import kiruna as K, bpy
    from mathutils.bvhtree import BVHTree
    cfg=K.k06(); bpy.context.view_layer.update(); objs=cfg['ids'][:-1]; G=[([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in objs]; ch=[]
    def walk(o):
        if o.type=='MESH': ch.append(o)
        for c in o.children: walk(c)
    [walk(o) for o in bpy.data.objects if o.type=='EMPTY' and o.name=='CHURCH']; V=[]; F=[]
    for o in ch: M=o.matrix_world; b=len(V); V+=[M@v.co for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    CB=BVHTree.FromPolygons(V,F); cb=(np.array(V).min(0),np.array(V).max(0)); P=json.load(open(R+'mapplan.json')); n=len(P['houses']); HS=[c.cell_contents for c in cfg['anim'].__closure__ if isinstance(c.cell_contents,list) and len(c.cell_contents)==n][0]
    def touch():
        tot={}
        for f in range(88):
            cfg['anim'](f/30); bpy.context.view_layer.update(); B=[]; bb=[]; T={}
            for o,(v,p) in zip(objs,G): M=o.matrix_world; w=[M@c for c in v]; B.append((w,p)); a=np.array(w); bb.append((a.min(0),a.max(0)))
            tree=lambda i: T.setdefault(i,None) or T.update({i:BVHTree.FromPolygons(*B[i])}) or T[i]
            for i in range(n):
                if (np.minimum(bb[i][1],cb[1])>np.maximum(bb[i][0],cb[0])).all() and tree(i).overlap(CB): tot.setdefault(('church',i),[]).append(f+324)
                for j in range(i+1,n):
                    if (np.minimum(bb[i][1],bb[j][1])>np.maximum(bb[i][0],bb[j][0])).all() and tree(i).overlap(tree(j)): tot.setdefault((i,j),[]).append(f+324)
        return tot
    rng=np.random.default_rng(1); best=touch(); print('contacts:',best); cnt=lambda T: sum(len(v) for v in T.values())
    for it in range(40):
        if not best: break
        i=int(rng.choice([a for q in best for a in q if a!='church'])); old=HS[i][1]['t0']; HS[i][1]['t0']=float(np.clip(old+rng.choice([-.10,-.07,-.04,.04,.07,.10]),.08,1.74)); t=touch(); print(it,i,t,flush=True)
        if cnt(t)<=cnt(best): best=t
        else: HS[i][1]['t0']=old
    print('left:',best)
    if not best: P['houses']=[h for _,h in HS]; json.dump(P,open(R+'mapplan.json','w')); print('saved')
if __name__=='__main__': sizes() if sys.argv[1]=='sizes' else check()
