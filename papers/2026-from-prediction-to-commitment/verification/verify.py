"""Exhaustive finite checks for From Prediction to Commitment. Python 3.10+."""
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import permutations, product
from math import erfc, sqrt, log, comb
import sys

def check(value):
    if not value:
        raise AssertionError("counterexample encountered")

def submasks(x):
    s=x
    while True:
        yield s
        if not s:
            return
        s=(s-1)&x

def prune(edges, roots, already, marks):
    """Edges follow topological IDs. Already canceled vertices are successor closed."""
    q=[]
    def offer(u):
        if not marks[u] and u not in already:
            marks[u]=1
            heappush(q,u)
    for r in roots:
        offer(r)
    order=[]
    while q:
        v=heappop(q)
        order.append(v)
        for u in edges[v]:
            offer(u)
    for u in order:
        marks[u]=0
    check(order==sorted(set(order)))
    return order

def replay(supports, costs, failed, order, edges, marks):
    """A batch of prepared operations. Charge the full cap on each cancellation."""
    live=set(range(len(costs)))
    unresolved=7
    cash=sum(c for d,c in zip(supports,costs) if d)
    paid=free=0
    canceled=set()
    for r in order:
        bit=1<<r
        unresolved ^= bit
        expected={u for u in live if supports[u]&bit and failed&bit}
        wave=prune(edges,[r],canceled,marks) if failed&bit else []
        check(set(wave)==expected)
        canceled.update(wave)
        live-=expected
        charge=sum(costs[u] for u in wave)
        paid+=charge
        new=sum(costs[u] for u in live if supports[u]&unresolved)
        release=cash-charge-new
        check(release>=0)
        free+=release
        cash=new
        check(cash+paid+free==sum(c for d,c in zip(supports,costs) if d))
    check(cash==0)
    return paid

def dags():
    # Three source vertices. Each of the three other vertices may have any
    # subset of earlier vertices as parents, including the empty subset.
    slots=[(i,j) for j in range(3,6) for i in range(j)]
    costs=(2,3,4,5,7,11)
    marks=bytearray(len(costs))
    traces=queries=duplicates=0
    for mask in range(1<<len(slots)):
        edges=[[] for _ in costs]
        d=[1,2,4,0,0,0]
        for k,(i,j) in enumerate(slots):
            if mask&(1<<k):
                edges[i].append(j)
                d[j]|=d[i]
        prices=[sum(c for s,c in zip(d,costs) if s&f) for f in range(8)]
        # Exclude unreachable vertices even if their nominal caps are positive.
        raw=list(zip(d,costs))
        live=[(h,w) for h,w in raw if h]
        bounds=(Q(1,100),Q(1,10),Q(1,10))
        beta=Q(1,50)
        check(screen(raw,bounds,beta)==screen(live,bounds,beta))
        check(screen(raw,bounds,beta)[1]==prices[7]-max(w for h,w in live if h==1))
        check(root_sets(raw,bounds,beta)==(prices[6],prices[6]))
        weights=[0]*8
        for s in range(1,8):
            weights[s]=prices[7]-prices[7^s]-sum(weights[t] for t in submasks(s) if t!=s)
            check(weights[s]==sum(c for h,c in zip(d,costs) if h==s))
        duplicates+=sum(prices[f] for f in (1,2,4))>prices[7]
        for f in range(8):
            check(sum(costs[u] for u in prune(edges,[i for i in range(3) if f&(1<<i)],set(),marks))==prices[f])
            # Start at the same snapshot, confirm all roots outside f.
            # Delete confirmed roots and merge equal surviving supports.
            w={i:weights[i] for i in range(1,8)}
            for r in range(3):
                if not (f & (1<<r)):
                    nxt={}
                    for key,value in w.items():
                        residual=key & ~(1<<r)
                        if residual:
                            nxt[residual]=nxt.get(residual,0)+value
                    w=nxt
            check(sum(w.values())==prices[f])
            queries+=1
            for order in permutations(range(3)):
                check(replay(d,costs,f,order,edges,marks)==prices[f])
                traces+=1
        check(not any(marks))  # independent test instrumentation, once per graph
    # Count graphs without overlap by classifying vertices by their sole
    # reachable root, with class zero reserved for unreachable vertices.
    def nonoverlap(counts,steps):
        if not steps:
            return 1
        total=0
        for i,n in enumerate(counts):
            ways=2**counts[0]*(1 if i==0 else 2**n-1)
            nxt=list(counts)
            nxt[i]+=1
            total+=ways*nonoverlap(nxt,steps-1)
        return total
    check(nonoverlap([0,1,1,1],3)==(1<<len(slots))-duplicates==278)
    return 1<<len(slots),queries,traces,duplicates

def envelopes():
    # All 255 nonempty families of feasible final failure masks.
    # A state fixes a subset of roots. Each transition fixes one more root.
    d=(1,2,4,3,6,7)
    costs=(2,3,4,5,7,11)
    price=[sum(c for s,c in zip(d,costs) if s&f) for f in range(8)]
    comparisons=0
    for fam in range(1,256):
        allowed=[i for i in range(8) if fam&(1<<i)]
        for known in range(8):
            for failed in submasks(known):
                before=[i for i in allowed if i&known==failed]
                if not before:
                    continue
                reserve=max(price[i]-price[failed] for i in before)
                for b in (1,2,4):
                    if b&known:
                        continue
                    children=[]
                    for x in (0,b):
                        after=[i for i in before if i&b==x]
                        if not after:
                            continue
                        debit=price[failed|x]-price[failed]
                        remaining=max(price[i]-price[failed|x] for i in after)
                        check(debit+remaining<=reserve)
                        comparisons+=1
                        children.append(debit+remaining)
                    check(max(children)==reserve)
    # For r open roots each branch has 2**(r-1) compatible outcomes.
    terms=[2*r*comb(3,r)*2**(3-r)*(256-2**(8-2**(r-1))) for r in range(1,4)]
    check(terms==[3072,4608,1440] and sum(terms)==comparisons==9120)
    return comparisons

def example():
    # Initial capital 16. Each row is (free, escrow, execution, compensation).
    state=(16,0,0,0)
    def enter(state,cost,cap):
        m,h,e,p=state
        return state if m<cost+cap else (m-cost-cap,h+cap,e+cost,p)
    rows=[state]
    for cost,cap in ((1,3),(1,4),(2,5)):
        state=enter(state,cost,cap)
        rows.append(state)
    check(enter(state,1,0)==state)
    check(enter(state,0,1)==state)
    rows.extend([(0,4,4,8),(4,0,4,8)])
    check(all(sum(row)==16 and min(row)>=0 for row in rows))
    check(rows[3]==(0,12,4,0))
    # Reconstruct both paths from the independent wave traversal.
    for first in [0,1]:
        canceled=set()
        m,h,e,p=rows[3]
        for i in [first,1-first]:
            wave=prune([[2],[2],[]],[i],canceled,bytearray(3)) if i==0 else []
            canceled.update(wave)
            debit=sum([3,4,5][u] for u in wave)
            left=[u for u in range(3) if u not in canceled and
                  [1,2,3][u]&((3^(1<<i)) if i==first else 0)]
            escrow=sum([3,4,5][u] for u in left)
            m,h,e,p=m+h-debit-escrow,escrow,e,p+debit
            if first==0:
                check((m,h,e,p)==rows[4+i])
        check((m,h,e,p)==rows[-1])
    print("ledger trace:",rows)

def loss(work,f):
    return sum(w for d,w in work if d&f)

def reserve(work,scenarios):
    return max(loss(work,f) for f in scenarios)

def upper(work,remaining,k):
    if k<0:
        raise ValueError("failure budget exhausted")
    singles=sorted((loss(work,r) for r in (1,2,4) if r&remaining),reverse=True)
    return min(sum(w for d,w in work),sum(singles[:k]))

def settle(work,r,fail):
    keep=[(d&~r,w) for d,w in work if not (fail and (d&r)) and (d&~r)]
    return keep,loss(work,r) if fail else 0

def budget_checks():
    # All seven support weights range independently over {0,1,2}.
    comparisons=gaps=0
    for weights in product(range(3),repeat=7):
        work=list(zip(range(1,8),weights))
        values=[loss(work,f) for f in range(8)]
        for k in range(4):
            exact=max(values[f] for f in range(8) if f.bit_count()<=k)
            u=upper(work,7,k)
            check(u>=exact)
            if k==0:
                check(u==exact==0)
            gaps+=u>exact
            for r in (1,2,4):
                for failed in range(min(k,1)+1):
                    after,debit=settle(work,r,failed)
                    check(debit+upper(after,7^r,k-failed)<=u)
                    comparisons+=1
    # Root A covers {1,2,3,4}, B {1,2,5}, C {3,4,6}.
    demo=[(s,1) for s in (3,3,5,5,2,4)]
    f=0
    for _ in range(2):
        f|=max((r for r in (1,2,4) if not f&r),key=lambda r:loss(demo,f|r))
    check(loss(demo,f)==5 and reserve(demo,range(7))==upper(demo,7,2)==6)
    print("budget transitions, strict upper gaps:",comparisons,gaps)

def boundaries():
    try:
        upper([(1,1)],1,-1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative failure budget was accepted")
    # Extend two old roots by a third. Each projected family is the
    # largest family over the old roots whose outcomes are all preserved.
    work=[(1,2),(2,3),(3,4)]
    cases=0
    for family in range(1,256):
        new=[f for f in range(8) if family&(1<<f)]
        old={f&3 for f in new}
        b=reserve(work,old)
        for d in range(1,8):
            plus=reserve(work+[(d,5)],new)
            check(plus>=b)
            for c in (0,2):
                threshold=c+plus-b
                for m in {0,max(0,threshold-1),threshold}:
                    check((m+b>=c+plus)==(m>=threshold))
                    if m+b>=c+plus:
                        check(0<=m+b-c-plus<=m-c)
            cases+=1
    check(cases==1785)
    print("admission extensions preserving every old outcome:",cases)

def interleaved(conservative=False):
    # Each root has one opportunity for admission and one resolution.
    # Admission j requires root j unresolved and also depends on the
    # next cyclic root if that root is still open. No look-ahead at outcomes.
    schedules=[s for s in permutations(range(6)) if all(s.index(i)<s.index(i+3) for i in range(3))]
    check(len(schedules)==90)
    traces=ok=no=steps=mixed=0
    for k in (1,2):
        initial=[f for f in range(8) if f.bit_count()<=k]
        for f in initial:
            for capital in (4,8,12,20):
                for s in schedules:
                    m,h,e,p=capital,0,0,0
                    work=[]
                    known=0
                    scenarios=initial[:]
                    saw_resolution=False
                    for event in s:
                        r=1<<(event%3)
                        if event<3:
                            d=(r|(1<<((event+1)%3)))&~known
                            extra=(d,(3,4,5)[event])
                            c=(1,1,2)[event]
                            next_work=work+[extra]
                            plus=(upper(next_work,7^known,k-(f&known).bit_count())
                                  if conservative else reserve(next_work,scenarios))
                            check(plus>=h)
                            if m+h>=c+plus:
                                check(m>=c and m-c>=plus-h)
                                m,h,e=m+h-c-plus,plus,e+c
                                work=next_work
                                ok+=1
                                mixed+=saw_resolution
                            else:
                                no+=1
                        else:
                            saw_resolution=True
                            known|=r
                            work,cap=settle(work,r,bool(f&r))
                            scenarios=[g&~r for g in scenarios if g&r==f&r]
                            h2=(upper(work,7^known,k-(f&known).bit_count())
                                if conservative else reserve(work,scenarios))
                            check(cap+h2<=h)
                            debit=cap if capital!=8 else cap//2
                            m,h,p=m+h-debit-h2,h2,p+debit
                            steps+=1
                        # Independent oracle: enumerate compatible original worlds.
                        oracle=max(sum(w for d,w in work if d&g) for g in initial if g&known==f&known)
                        if conservative:
                            # Compute top-k sum by explicitly choosing subsets of live roots.
                            kleft=k-(known&f).bit_count()
                            summed=max(sum(loss(work,b) for b in (1,2,4) if bits&b)
                                       for bits in submasks(7^known) if bits.bit_count()<=kleft)
                            check(h==min(summed,sum(w for _,w in work)) and h>=oracle)
                        else:
                            check(h==oracle)
                        check(m>=0 and h>=0 and m+h+e+p==capital)
                    check(h==0 and not work)
                    traces+=1
    check(no>0 and mixed>0)
    print("conservative" if conservative else "exact", "mixed schedule traces, admissions, rejections, resolutions, admissions after evidence:",
          traces,ok,no,steps,mixed)

def solve(rows,n):
    # Gauss-Jordan solution of a square system over rational numbers.
    a=[list(map(Q,row)) for row in rows]
    for i in range(n):
        z=next((j for j in range(i,n) if a[j][i]),None)
        if z is None:
            return None
        a[i],a[z]=a[z],a[i]
        a[i]=[x/a[i][i] for x in a[i]]
        for j in range(n):
            if j!=i and a[j][i]:
                a[j]=[x-a[j][i]*y for x,y in zip(a[j],a[i])]
    return tuple(r[-1] for r in a)

def vertices(bounds):
    # Full scenario family. Enumerate bases of the actual <= marginal LP.
    from itertools import combinations
    n=1<<len(bounds)
    eq=(1,)*n+(1,)
    inequalities=[tuple(-int(i==j) for i in range(n))+(0,) for j in range(n)]
    for j,p in enumerate(bounds):
        inequalities.append(tuple(int(bool(f&(1<<j))) for f in range(n))+(p,))
    result=set()
    for basis in combinations(inequalities,n-1):
        x=solve([eq,*basis],n)
        if x and all(sum(a*b for a,b in zip(row,x))<=row[-1] for row in inequalities):
            result.add(x)
    check(bool(result))
    return result

def price(work,bounds,beta):
    from math import prod
    vs=vertices(bounds)
    values=[loss(work,f) for f in range(1<<len(bounds))]
    independent=tuple(prod(p if f&(1<<i) else 1-p for i,p in enumerate(bounds))
                      for f in range(len(values)))
    def tail(q,b):
        return sum((p for w,p in zip(values,q) if w>b),Q(0))
    levels=sorted(set(values))
    tails=[max(tail(q,b) for q in vs) for b in levels]
    ind=next(b for b in levels if tail(independent,b)<=beta)
    rob=next(b for b,t in zip(levels,tails) if t<=beta)
    return ind,rob,max(values),tails

def risk():
    p=Q(1,10)
    beta=Q(1,50)
    a=[(1,3),(2,4),(3,5)]
    b=list(zip((1,2,4,3,6,7),(2,3,4,5,7,11)))
    first=price(a,[p,p],beta)
    second=price(b,[p]*3,beta)
    check(first==(9,12,12,[2*p,p,p,0]))
    check(second[:3]==(28,32,32))
    check(second[3]==[3*p,2*p,2*p,Q(3,20),p,p,p,0])
    check(price(a,[p,Q(1,100)],beta)[1]==8)
    check(price(a,[p,p],p)[1]==8)
    check(price([(3,5)],[p,p],Q(3,20))[3]==[2*p,0])
    triangle=price([(3,1),(6,1),(5,1)],[p]*3,Q(3,20))
    check(price([(3,1),(6,1),(5,1)],[p]*3,Q(149,1000))[1]==3)
    check(triangle[1]==2 and triangle[3]==[3*p,Q(3,20),0])
    print("shipment worst tails:",*[str(t) for t in first[3]])
    print("independent / robust / strict:",first[:3],second[:3])

def screen(work,bounds,beta):
    """Full scenario family, positive caps only in the minimum.
    Work uses bit masks. Iterate only over set bits of each actual support."""
    best=Q(0)
    smallest=None
    total=0
    for d,w in work:
        if not d or w<=0:
            continue
        total+=w
        s=Q(0)
        while d:
            bit=d&-d
            s+=bounds[bit.bit_length()-1]
            d-=bit
        smallest=s if smallest is None else min(smallest,s)
        if s<=beta:
            best=max(best,w)
    return smallest,total-best

def tail_examples():
    def var_es(law,beta):
        left=beta
        amount=Q(0)
        for value,mass in sorted(law,reverse=True):
            take=min(mass,left)
            amount+=take*value
            left-=take
        check(left==0)
        q=min(t for t,_ in law if sum(m for x,m in law if x>t)<=beta)
        return q,amount/beta
    beta=Q(1,50)
    p=Q(3,200)
    single=[(0,1-p),(10,p)]
    joint=[(x+y,a*b) for x,a in single for y,b in single]
    check(var_es(single,beta)[0]==0 and var_es(joint,beta)[0]==10)
    check(var_es(single,beta/2)[0]==10)
    check(1-(1-p)**2==Q(1191,40000))
    shipment=list(zip((0,8,9,12),map(lambda n:Q(n,100),(81,9,9,1))))
    check(var_es(shipment,beta)==(9,Q(21,2)))
    check(screen([(1,3),(2,4),(3,5)],(Q(1,10),Q(1,100)),beta)==(Q(1,100),8))
    check(screen([(1,0),(2,5)],(0,Q(1,5)),beta)==(Q(1,5),5))
    check(screen([(1,0),(2,0)],(0,0),beta)==(None,0))
    # Three disjoint pairs. Eight transversals of equal mass 1/40.
    sets=[f for f in range(64) if all((f&d).bit_count()==1 for d in (3,12,48))]
    check(len(sets)==8 and all(sum(bool(f&(1<<j)) for f in sets)*Q(1,40)==Q(1,10) for j in range(6)))
    check(screen([(3,1),(12,1),(48,1)],(Q(1,10),)*6,Q(1,5))[0]==len(sets)*Q(1,40))
    print("two batches: individual VaR 0, pooled VaR 10, joint positive-loss probability 1191/40000")
    print("shipment VaR 9, expected shortfall 21/2; three pairs: 8 minimal sets, packing 1/5")

def root_sets(work,bounds,beta):
    """Full family. Compare the grouped scan with the best binary cover."""
    full=(1<<len(bounds))-1
    total=loss(work,full)
    weight={}
    for d,w in work:
        if d:
            weight[d]=weight.get(d,0)+w
    grouped=screen(list(weight.items()),bounds,beta)[1]
    best=total
    for x in range(full+1):
        cost=sum(p for j,p in enumerate(bounds) if x&(1<<j))
        if cost<=beta:
            amount=loss(work,full^x)
            check(amount==total-sum(w for d,w in weight.items() if d&x==d))
            best=min(best,amount)
    return grouped,best

def set_examples():
    work=[(1,2),(1,3),(2,4)]
    p=(Q(1,100),Q(1,10))
    beta=Q(1,50)
    check(screen(work,p,beta)[1]==6)
    check(root_sets(work,p,beta)==(4,4))
    check(price(work,p,beta)[1]==4)
    check(root_sets([(1,1),(2,1)],[Q(1,100)]*2,beta)==(1,0))
    check(price([(1,1),(2,1)],[Q(1,100)]*2,beta)[1]==0)
    check(root_sets([(3,1),(6,1),(5,1)],[Q(1,10)]*3,Q(3,20))==(3,3))
    print("repeated support: strict 9, scan 6, grouped 4, root set 4, robust 4")

def fractional_cost(work,bounds,b,family=None):
    # Enumerate vertices in root space. Each row imposes y(F) >= 1
    # for an inclusion-minimal scenario whose capped loss exceeds b.
    from itertools import combinations
    n=len(bounds)
    if family is None:
        family=range(1<<n)
    bad=[f for f in family if loss(work,f)>b]
    minimal=[f for f in bad if not any(g!=f and (f&g)==g for g in bad)]
    rows=[tuple(int(i==j) for i in range(n))+(0,) for j in range(n)]
    rows.extend(tuple(int(bool(f&(1<<j))) for j in range(n))+(1,) for f in minimal)
    values=[]
    for basis in combinations(rows,n):
        x=solve(basis,n)
        if x and all(sum(a*t for a,t in zip(row,x))>=row[-1] for row in rows):
            values.append(sum(p*t for p,t in zip(bounds,x)))
    return min(values)

def family_checks():
    """Use the face of the scenario LP with excluded probabilities fixed to zero.
    Every vertex of this face is a vertex of the full polytope."""
    def face(vs,allowed):
        return [q for q in vs if all(not t or f in allowed for f,t in enumerate(q))]
    def tail(vs,work,b):
        return max(sum(t for f,t in enumerate(q) if loss(work,f)>b) for q in vs)

    # Vary all 255 nonempty scenario families, including non-downward-closed ones.
    n_equal=n_strict=n_binary=n_absent=n_gap=n_infeasible=0
    triangle=[(3,1),(6,1),(5,1)]
    for work,p in [(triangle,(Q(1,10),)*3), ([(1,1),(2,1),(4,1)],(Q(3,5),)*3)]:
        vs=vertices(p)
        unrestricted=[tail(vs,work,b) for b in range(4)]
        for mask in range(1,256):
            family={f for f in range(8) if mask&(1<<f)}
            laws=face(vs,family)
            if not laws:
                check(0 not in family)
                n_infeasible+=1
                continue
            for b in range(4):
                t=tail(laws,work,b)
                cover=min(1,fractional_cost(work,p,b,family))
                check(t<=cover<=unrestricted[b])
                if 0 not in family:
                    n_absent+=1
                    n_gap+=int(t<cover)
                    continue
                check(t==cover)
                n_equal+=1
                n_strict+=int(t<unrestricted[b])
                if work==triangle and family=={0,1,2,4} and b==1:
                    check(reserve(work,family)==2 and t==Q(3,10))
                for x in range(8):
                    cost=sum(p[j] for j in range(3) if x&(1<<j))
                    safe=reserve(work,[f for f in family if not x&f])
                    hits=all(x&f for f in family if loss(work,f)>b)
                    check(hits==(safe<=b))
                    if hits:
                        check(t<=cost)
                    n_binary+=1
    check(n_equal==1024 and n_binary==8192 and n_gap>0)
    check(n_absent+4*n_infeasible==2*127*4)
    print("families with empty scenario: exact tails, strict improvements over full family, binary tests:",
          n_equal,n_strict,n_binary)
    print("without empty scenario: feasible tails, strict cover gaps, infeasible programs:",
          n_absent,n_gap,n_infeasible)
    work=[(1,1),(2,1)]
    p=(Q(3,5),)*2
    family={1,2,3}
    check(tail(face(vertices(p),family),work,1)==Q(1,5))
    check(fractional_cost(work,p,1,family)==Q(3,5))
    # Subject to a 0.02 budget, largest cap first chooses only root 1.
    work=[(1,5),(2,3),(4,3)]
    p=(Q(2,100),Q(1,100),Q(1,100))
    beta=Q(2,100)
    x=0
    left=beta
    for d,w in sorted(work,key=lambda item:-item[1]):
        weight=p[d.bit_length()-1]
        if weight<=left:
            x|=d
            left-=weight
    check(x==1 and loss(work,7^x)==6 and root_sets(work,p,beta)==(6,5))
    print("without empty scenario: exact 1/5, cover 3/5; knapsack: largest cap first 6, best set 5")


def packing():
    # Compare a full probability LP with a smaller LP on minimal full-loss
    # scenarios. Different variables and different constraint sets.
    from itertools import combinations
    count=tight=probes=certs=scan_equal=set_equal=better=dual_cases=0
    for bounds in [(Q(1,10),)*3,(Q(1,10),Q(1,5),Q(1,2)),(Q(3,5),)*3]:
        full=vertices(bounds)
        for mask in range(1,128):
            work=[(d,1) for d in range(1,8) if mask&(1<<(d-1))]
            maxsets=[f for f in range(8) if loss(work,f)==len(work)]
            h=[f for f in maxsets if not any(g!=f and g&f==g for g in maxsets)]
            n=len(h)
            constraints=[tuple(-int(i==j) for i in range(n))+(0,) for j in range(n)]
            for j,p in enumerate(bounds):
                constraints.append(tuple(int(bool(f&(1<<j))) for f in h)+(p,))
            optimum=Q(0)
            for basis in combinations(constraints,n):
                x=solve(basis,n)
                if x and all(sum(a*b for a,b in zip(row,x))<=row[-1] for row in constraints):
                    optimum=max(optimum,sum(x))
            exact=max(sum(q[f] for f in maxsets) for q in full)
            check(exact==min(1,optimum))
            B=len(work)
            cheap,_=screen(work,bounds,Q(1,50))
            check(optimum<=cheap)
            tight+=int(optimum==cheap)
            if all(not (d&e) for (d,_),(e,_) in combinations(work,2)):
                check(cheap==optimum)
            # Probe 9 fixed tolerances and the exact threshold where admissible.
            grid={Q(i,10) for i in range(1,10)}
            if 0<optimum<1:
                grid.update([optimum,optimum-Q(1,1000)])
            tails={t:max(sum(q[f] for f in range(8) if loss(work,f)>t) for q in full)
                   for t in range(B+1)}
            frac={t:fractional_cost(work,bounds,t) for t in tails}
            prev=max(loss(work,f) for f in range(8) if f not in maxsets)
            check(frac[prev]==optimum)  # Compare before truncation at one.
            for t,cost in frac.items():
                check(min(Q(1),cost)==tails[t])
                dual_cases+=1
            for beta in grid:
                rob=min(t for t,a in tails.items() if a<=beta)
                check((rob<B)==(optimum<=beta))
                check(rob==min(t for t,cost in frac.items() if cost<=beta))
                _,ceiling=screen(work,bounds,beta)
                check(rob<=ceiling<=B)
                grouped,choice=root_sets(work,bounds,beta)
                check(rob<=choice<=grouped<=ceiling)
                scan_equal+=int(rob==ceiling)
                set_equal+=int(rob==choice)
                better+=int(choice<ceiling)
                certs+=int(ceiling<B)
                probes+=1
            count+=1
    check(count==381 and tight==377)
    check((probes,scan_equal,set_equal,better)==(3799,2207,3767,1560))
    print("fractional-cover tail comparisons:",dual_cases)
    print("scan exact, best root set exact, improvement over scan:",scan_equal,set_equal,better)
    print("packing comparisons, tight single-support bounds:",count,tight)
    print("threshold and reserve probes, certified reductions:",probes,certs)

def pools():
    count=gaps=0
    for weights in product(range(3),repeat=6):
        work=list(zip((1,2,4,3,6,7),weights))
        for k in (1,2,3):
            worlds=[f for f in range(8) if f.bit_count()<=k]
            curves=[[loss(part,f) for f in worlds] for part in [work[:3],work[3:]]]
            peaks=list(map(max,curves))
            pooled=reserve(work,worlds)
            gaps+=int(pooled<sum(peaks))
            simultaneous=any(list(pair)==peaks for pair in zip(*curves))
            check(pooled<=sum(peaks) and (pooled==sum(peaks))==simultaneous)
            count+=1
    check(gaps==216)
    print("two-account comparisons, strict savings:",count,gaps)

def geometry():
    def score(s):
        d1,d2=s+1,.5-s
        check(d1<d2 and .5<=-s<=2)
        return erfc((d2-d1)/(.2*sqrt(2)))/2
    rho=score(-.9)
    # The distance difference decreases with s, so the right endpoint maximizes rho.
    largest=score(-.85)
    check(score(-.95)<rho<largest<1e-9 and 9.86e-10<largest<9.87e-10)
    a=log(100)
    buffer=lambda x:sqrt(20*x*(1-x)*a)+2*a/3
    check(buffer(largest)+10*largest<3.1<10)
    print("score at -0.9 = %.9g, interval maximum = %.9g"%(rho,largest))
    print("nominal buffer = %.8f, actual loss = 10"%buffer(rho))

if __name__=="__main__":
    print("Python",sys.version.split()[0])
    example()
    geometry()
    risk()
    packing()
    family_checks()
    set_examples()
    tail_examples()
    print("DAGs, failure queries, ordered traces, DAGs with overlap:",dags())
    print("feasible one-root transitions in restricted families:",envelopes())
    interleaved()
    interleaved(True)
    budget_checks()
    boundaries()
    pools()
    print("PASS")
