"""Pure reference functions; synthetic fixture, no new authority or runtime write."""
from copy import deepcopy
from fractions import Fraction

def nat(v):
    if type(v) is not int or v<0: raise ValueError('expected nonnegative integer quantum')
    return v

def transfer(accounts, payer, receiver, amount, allowed):
    nat(amount)
    if payer==receiver or not allowed or payer not in accounts or receiver not in accounts or accounts[payer]<amount: raise ValueError('transfer refused')
    for v in accounts.values(): nat(v)
    out=dict(accounts);out[payer]-=amount;out[receiver]+=amount
    return out

def duration_union(intervals, start, end):
    if not 0<=start<=end: raise ValueError('invalid horizon')
    merged=[]
    for a,b in sorted(intervals):
        if a>b: raise ValueError('invalid interval')
        a,b=max(a,start),min(b,end)
        if a>=b: continue
        if merged and a<=merged[-1][1]: merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else: merged.append((a,b))
    return sum(b-a for a,b in merged)

def feasible(agent,task,book,group):
    a,b=task['start'],task['end']
    if type(a) is not int or type(b) is not int or not 0<=a<b<=agent['horizon']: return False
    if not task.get('authorized',False) or task['skill'] not in agent['skills'] or (agent['uid'] not in group['members'] and agent['uid'] not in task.get('external_mandates',[])): return False
    if group['kind']=='crew' and task.get('mission',False) and not agent.get('mission_certified',False): return False
    return all(b<=x['start'] or a>=x['end'] for x in book)

def allocate(group, agents, tasks, policy='priority'):
    """Explicit candidate scheduling policy, not universally optimal or canonical."""
    if group['kind'] not in ('household','crew'): raise ValueError('group kind')
    if len({t['uid'] for t in tasks})!=len(tasks) or len({a['uid'] for a in agents})!=len(agents): raise ValueError('duplicate UID')
    if policy not in ('priority','deadline'): raise ValueError('unknown policy')
    book={a['uid']:[{'start':x[0],'end':x[1],'uid':'blocked'} for x in a['blocked']] for a in agents}
    assigned=[];uncovered=[]
    key=lambda t: ((-t['priority'],t['end']) if policy=='priority' else (t['end'],-t['priority']))+(t['uid'],)
    for t in sorted(tasks,key=key):
        eligible=[a for a in sorted(agents,key=lambda a:a['uid']) if feasible(a,t,book[a['uid']],group)]
        if not eligible: uncovered.append({'uid':t['uid'],'kind':t['kind'],'beneficiary':t.get('beneficiary'),'minutes':t['end']-t['start'],'reason':'no eligible free authorized agent'});continue
        who=eligible[0]['uid']; book[who].append(t);assigned.append({'uid':t['uid'],'agent':who,'kind':t['kind'],'beneficiary':t.get('beneficiary'),'start':t['start'],'end':t['end']})
    return {'group':group['uid'],'assigned':assigned,'uncovered':uncovered,'occupied':{a['uid']:duration_union([(x['start'],x['end']) for x in book[a['uid']]],0,a['horizon']) for a in agents}}

def allocate_exact(group, agents, tasks):
    """Small-case oracle, lexicographic priority, bounded exhaustive assignments."""
    if len(tasks)>12 or len(agents)>6: raise ValueError('oracle domain exceeded')
    if len({t['uid'] for t in tasks})!=len(tasks) or len({a['uid'] for a in agents})!=len(agents):raise ValueError('duplicate UID')
    ordered=sorted(tasks,key=lambda t:(-t['priority'],t['end'],t['uid']))
    agents=sorted(agents,key=lambda a:a['uid'])
    book={a['uid']:[{'start':x[0],'end':x[1]} for x in a['blocked']] for a in agents};best=None
    def visit(i, choices):
        nonlocal best
        if i==len(ordered):
            value=tuple(x is not None for x in choices)
            if best is None or value>best[0]:best=(value,choices[:])
            return
        t=ordered[i]
        for a in agents:
            uid=a['uid']
            if feasible(a,t,book[uid],group):
                book[uid].append(t);visit(i+1,choices+[uid]);book[uid].pop()
        visit(i+1,choices+[None])
    visit(0,[])
    return {'group':group['uid'],'assigned':[{**t,'agent':uid} for t,uid in zip(ordered,best[1]) if uid is not None], 'uncovered':[t['uid'] for t,uid in zip(ordered,best[1]) if uid is None]}

def reserve(existing, request, capacity):
    """Pure proposed reservation of one resource; capacity in integer quanta."""
    nat(capacity);nat(request['quantity'])
    if not request.get('authorized') or request['start']>=request['end'] or request['quantity']==0 or request['uid'] in {r['uid'] for r in existing}:raise ValueError('invalid reservation')
    all_rows=existing+[request]
    if any(r['start']>=r['end'] or nat(r['quantity'])==0 for r in all_rows):raise ValueError('invalid reservation')
    for t in sorted({r['start'] for r in all_rows}|{r['end'] for r in all_rows}):
        if sum(r['quantity'] for r in all_rows if r['start']<=t<r['end'])>capacity:raise ValueError('capacity exceeded')
    return deepcopy(all_rows)

def les(budget,prices,minima,weights):
    nat(budget); n=len(prices)
    if not n or len(minima)!=n or len(weights)!=n or any(type(p)is not int or p<=0 for p in prices) or any(type(q)is not int or q<0 for q in minima) or any(w<0 for w in weights) or sum(weights)!=1: raise ValueError('invalid LES')
    floor=sum(p*q for p,q in zip(prices,minima));res=budget-floor
    if res<0: raise ValueError('infeasible minima')
    # exact continuous candidate, not an inventory commit; explicit rounding deferred
    return [Fraction(q)+Fraction(w)*res/p for p,q,w in zip(prices,minima,weights)]

def ration(budget,prices,minima,stocks,policy):
    nat(budget); n=len(prices)
    if not n or len(minima)!=n or len(stocks)!=n or any(type(p)is not int or p<=0 for p in prices): raise ValueError('invalid inputs')
    for v in list(minima)+list(stocks):nat(v)
    q=[0]*n
    if policy=='priority':
        for k in range(n): q[k]=min(minima[k],stocks[k],budget//prices[k]);budget-=q[k]*prices[k]
    elif policy=='proportional':
        denom=sum(p*m for p,m in zip(prices,minima)); ratio=min(Fraction(1),Fraction(budget,denom)) if denom else Fraction(1)
        q=[min(s,int(m*ratio)) for s,m in zip(stocks,minima)];budget-=sum(p*x for p,x in zip(prices,q))
    else: raise ValueError('unknown rationing')
    return {'quantity':q,'unmet':[m-x for m,x in zip(minima,q)],'stock_remaining':[s-x for s,x in zip(stocks,q)],'budget_remaining':budget}

def care_tasks(deficits, template):
    """Inputs are functional needs; durations from explicit scenario template, never inferred from ADL score."""
    if set(deficits)-set(template): raise ValueError('no task recipe for deficit')
    return [{'function':k,'count':nat(n),'skill':template[k]['skill'],'minutes':nat(template[k]['minutes'])*n} for k,n in sorted(deficits.items()) if n]

def project_group(state):
    """Read-only summary, not a second authority; source group and commitments preserved separately."""
    return {'cash':sum(state['accounts'].values()),'members':len(state['members']),'obligations':len(state['obligations'])}

def partition(state, detailed):
    detailed=set(detailed)
    if not detailed<=set(state['members']): raise ValueError('unknown UID')
    return {'detail':{k:deepcopy(v) for k,v in state['members'].items() if k in detailed},'residual':{k:deepcopy(v) for k,v in state['members'].items() if k not in detailed},'accounts':deepcopy(state['accounts']),'obligations':deepcopy(state['obligations'])}

def restore(parts):
    if parts['detail'].keys() & parts['residual'].keys(): raise ValueError('duplicate authority')
    return {'members':{**parts['detail'],**parts['residual']},'accounts':parts['accounts'],'obligations':parts['obligations']}
