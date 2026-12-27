def spl(P,n):
    """smooth open curve through points (Catmull-Rom)"""
    A=[tuple(2*a-b for a,b in zip(P[0],P[1]))]+list(P)+[tuple(2*a-b for a,b in zip(P[-1],P[-2]))]; o=[]
    for i in range(1,len(A)-2):
        a,b,c,d=A[i-1:i+3]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return o+[tuple(P[-1])]
