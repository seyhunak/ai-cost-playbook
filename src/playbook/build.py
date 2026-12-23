"""Builds build/playbook.html, which render.js prints to PDF. Run from the repo root."""
import html, json, os, re, sys
sys.path.insert(0,'src/example'); sys.dont_write_bytecode=True
import cost
INK,MUT,LINE,SOFT='#141a26','#566072','#d5dae3','#f2f4f8'
AG,HU='#3f5a14','#e8590c'; AGS,HUS='#ebf1dc','#fdeadf'; S1,S2='#a3adbd','#2f3a4f'

def fo(x,y,w,h,t,cls=''):
    return f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}"><div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}" style="height:{h}px"><span>{t}</span></div></foreignObject>'
def box(x,y,w,h,t,fill,stroke,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'+fo(x+5,y+2,w-10,h-4,t,cls)
def tx(x,y,t,a='start',s=11.5,f=INK,w=400): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" fill="{f}" font-weight="{w}">{t}</text>'
def ln(x1,y1,x2,y2,c=MUT,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def path(d,c=MUT,w=1.4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def dia(x,y,r,f=HU,t=''): return f'<path d="M{x} {y-r}L{x+r} {y}L{x} {y+r}L{x-r} {y}Z" fill="{f}"/>'+(tx(x,y+4,t,'middle',11,'#fff',700) if t else '')
DEFS=f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="{MUT}"/></marker></defs>'
def svg(h,c,label,w=674): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">{DEFS}{c}</svg>'
def fig(title,s,cap=''): return f'<figure><figcaption class="ft">{title}</figcaption>{s}'+(f'<div class="cap">{cap}</div>' if cap else '')+'</figure>'
def bar(x,y,w,h,f):
    r=min(4,w/2); return f'<path d="M{x} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x}Z" fill="{f}"/>'
def table(head,rows,widths,cls=''):
    c=''.join(f'<col style="width:{w}%">' for w in widths)
    o=f'<table class="{cls}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in head)+'</tr></thead><tbody>'
    for r in rows: o+=f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>'
    return o+'</tbody></table>'
P=[]
def page(body,sec=''):
    n=len(P)+1
    P.append(f'<section class="page"><div class="body">{body}</div><footer><span>AI cost playbook</span><span>{sec}</span><span>{n}</span></footer></section>')
def h1(i,t): return f'<h1 id="s{i}">{i}. {t}</h1>'
load=lambda f: json.load(open(f,encoding='utf-8'))
A,WORK,PRICES=load('src/content/methods.json'),load('src/example/workload.json'),load('src/example/prices.json')
sup=lambda t: re.sub(r'\{([\d,]+)\}',r'<sup>\1</sup>',t)
STYLE={'q':(SOFT,'#b9c1ce',''),'p':('#fff',S1,''),'m':('#fff',INK,''),'r':(AGS,AG,''),'d':(HUS,HU,''),'s':(AG,AG,'w'),'a':(S2,S2,'w b')}
def diagram(a):
    """Draws the nodes and edges that the slide deck also uses."""
    s=''
    for x,y,w,h,k,t in a['nodes']:
        if k=='g': s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{S1}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    for e in a['edges']:
        pts=e if not isinstance(e[-1],str) else e[:-1]
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        s+=path(d).replace('/>',' marker-start="url(#a)"/>') if isinstance(e[-1],str) else path(d)
    for x,y,w,h,k,t in a['nodes']:
        if k!='g': f,st,c=STYLE[k]; s+=box(x,y,w,h,t,f,st,c)
    for x,y,t in a['labels']: s+=tx(x,y,t,s=12,f=MUT)
    return svg(a['h'],s,a['name']+': '+a['tag']+'. '+' '.join(a['how']))
def num(v,u,whole=False,dp=1): return (f'{v:,.0f}' if whole else f'{v:.{dp}f}')+u
def chart(c,left=214,width=370):
    S=c['series']; two=len(S)>1; bh=11 if two else 17; gap=(len(S)*bh+9) if two else 25; dp=c.get('dp',1); wh=all(float(v).is_integer() for r in c['values'] for v in r)
    s=''; y=0; k=width/c['max']
    if two:
        for i,n in enumerate(S): s+=f'<rect x="{left+i*190}" y="0" width="11" height="11" rx="2" fill="{[S1,AG][i]}"/>'+tx(left+17+i*190,10,n,s=12)
        y=22
    y0=y
    for j,l in enumerate(c['labels']):
        s+=tx(left-10,y+(len(S)*bh)/2+4,l,'end',12.3)
        for i in range(len(S)):
            v=c['values'][i][j]; f=[S1,AG][i] if two else (AG if j in c['hi'] else S1); yy=y+i*(bh+1)
            s+=bar(left,yy,v*k,bh,f)+tx(left+v*k+7,yy+bh-1.5 if two else yy+13,c.get('pre','')+num(v,c['unit'],wh,dp),w=700,s=11.4 if two else 11.8)
        y+=gap
    s+=f'<line x1="{left}" y1="{y0-3}" x2="{left}" y2="{y-6}" stroke="{MUT}"/>'
    return svg(y-4,s,c['title']+'. '+' '.join(f"{l}: "+', '.join(f'{n} {c.get("pre","")}{num(c["values"][i][j],c["unit"],wh,dp)}' for i,n in enumerate(S))+'.' for j,l in enumerate(c['labels'])))
def pseudo(L): return '<pre class="code">'+re.sub(r'(#.*)',r'<i>\1</i>',html.escape('\n'.join(L),quote=False))+'</pre>'
ul=lambda L: '<ul>'+''.join(f'<li>{t}</li>' for t in L)+'</ul>'
KEY='<div class="key wrap">'+''.join(f'<span><i style="background:{f};border:1.3px solid {s}"></i>{t}</span>' for f,s,t in [(AGS,AG,'Where you save'),(HUS,HU,'Where quality can drop'),('#fff',INK,'AI model'),('#fff',S1,'Ordinary code')])+'</div>'
GROUPS=[('Use fewer tokens','Send and write less',[1,2]),('Reuse work','Do not pay twice',[3,4]),('Pay a lower price','Same job, cheaper rate',[5,6,7]),('Own the model','Fixed costs, not per use',[8,9])]
est=lambda *m,w=WORK: cost.estimate(w,PRICES,m)
usd=lambda v: f'${v:,.0f}'
BASE=est(); SAFE,ALL=(1,2,3,7),(1,2,3,4,6,7)

# ---------- 1 cover: the nine diagrams, drawn small
W='#fff'; fnt='style="font-family:Archivo"'
s=''
for i,a in enumerate(A):
    k=.292; ox=60+i%3*238; oy=470+i//3*176; dy=(118-a['h']*k)/2
    g=''
    for e in a['edges']: g+='<path d="M'+'L'.join(f'{x} {y}' for x,y in e)+f'" fill="none" stroke="{W}" stroke-width="5"/>'
    for x,y,w,h,t,_ in a['nodes']:
        f=HU if t=='d' else W if t in 'ra' else 'none' if t=='g' else AG
        g+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{HU if t=="d" else W}" stroke-width="7"/>'
    s+=f'<g transform="translate({ox} {oy+dy:.1f}) scale({k})">{g}</g><text x="{ox}" y="{oy+138}" font-size="15" font-weight="600" fill="{W}" {fnt}>{a["n"]}. {a["name"]}</text>'
P.append(f"""<section class="page cover"><svg viewBox="0 0 794 1123" width="794" height="1123" aria-hidden="true">{s}</svg>
<div class="ct"><h1>The AI cost playbook</h1><p>Nine ways to cut your AI bill, and what each one costs you in quality</p></div>
<div class="cb"><span><i class="d"></i>Where quality can drop</span><span class="r">December 2026</span></div></section>""")

# ---------- 2 summary
toc=[('Start here',[('map','Find your saving',3),('base','Before you cut anything',4)]),('The nine methods',[(f's{a["n"]}',f'{a["n"]}. {a["name"]}',4+a['n']) for a in A]),('Decide and run',[('side','Side by side',14),('mis','When a saving is not one',15),('mix','Combine them',16),('stat','Cost per solved task',17),('ex','A worked example',18),('plan','Cut in this order',19),('ck','Checklist',20),('src','Sources',21)])]
page(f"""<h1 class="plain">The short version</h1>
<p class="lead">You can often cut an AI bill by more than half. The hard part is doing it without paying more somewhere else, in wrong answers, repeated work and unhappy users.</p>
<p>AI models charge by the token, a piece of text a little shorter than a word. You pay for every token the model reads and more for every token it writes. This playbook covers nine ways to pay less, and says what each one can break.</p>
<h2>Five rules</h2>
<ol class="rules">
<li><b>Find out where the money goes first.</b> The right method for long prompts is the wrong one for long answers.</li>
<li><b>Take the savings that do not touch quality first.</b> Prompt caching and batching keep the same model and the same text.</li>
<li><b>Count the cost per solved task.</b> A cheap answer that is wrong still costs money, and so does fixing it.</li>
<li><b>Never lower quality without a test.</b> If you cannot measure a loss, you will hear about it from users.</li>
<li><b>Do not add savings together.</b> They overlap, so two savings of 50% leave a quarter of the bill, not zero.</li></ol>
<div class="two"><div><h2>Who this is for</h2><p>Engineers who build with language models, and the product and finance people who ask why the bill is growing.</p><h2>How to use it</h2><p>Find your situation on <a href="#map">page 3</a>. Each method then has one page with a diagram, pseudocode, published evidence and common failures. <a href="#ex">Page 18</a> runs a small calculator that you can fill with your own numbers.</p>
<h2>How to read the diagrams</h2>{KEY}<p class="small">Green shows where the saving comes from. Orange shows where the answers can get worse, so that is the part to test.</p></div>
<nav class="tight">"""+''.join(f'<h2>{g}</h2>'+''.join(f'<a href="#{i}"><span>{t}</span><span>{p}</span></a>' for i,t,p in L) for g,L in toc)+'</nav></div>','Summary')

# ---------- 3 map
RISK=(1,2,4,5,6,8,9); s=''
for i,(q,b,L) in enumerate(GROUPS):
    x=i*172; s+=f'<rect x="{x}" y="4" width="158" height="52" rx="5" fill="{AG}"/>'+fo(x+4,6,150,48,f'<b>{q}</b><br>{b}','w s')+(ln(x+158,30,x+172,30) if i<3 else '')
    for j,n in enumerate(L):
        f,st,c=STYLE['d' if n in RISK else 'r']; s+=box(x+4,68+j*36,150,29,f'{n}. {A[n-1]["name"] if n!=8 else "Fine-tuning"}',f,st,c)
page(f"""<h1 id="map">Find your saving</h1>
<p class="lead">There are only four ways to pay less: use fewer tokens, reuse work, pay a lower price, or own the model. Work from left to right, because the later ones take longer and are harder to undo.</p>
{fig('Four ways to pay less, nine methods',svg(174,s,'Use fewer tokens: shorter prompts and shorter answers. Reuse work: prompt caching and answer caching. Pay a lower price: smaller models, routing and batching. Own the model: fine-tuning and running your own model.'),'Green methods keep the same model and the same text, so no loss of quality is expected. Orange ones need an eval.')}
<h2>Start from where the money goes</h2>
{table(['What you see in your bill','Try first','Watch for'],[
['The same long instructions in every request','3. Prompt caching','Something at the top that changes'],
['Prompts full of old rules, tools and documents','1. Shorter prompts','A cut fact that mattered'],
['Long answers that people skim','2. Shorter answers','Hard questions that need reasoning'],
['Many people asking the same thing','4. Answer caching','Similar questions with different answers'],
['Reports or labels that nobody waits for','7. Batching','Results that arrive late, or not at all'],
['A large model doing simple work','5. Smaller models','Hard cases hidden by a good average'],
['Easy and hard requests mixed together','6. Routing','A router that loses to one good model'],
['One narrow task with most of the traffic','8. Fine-tuning a small model','Upkeep, and new models that catch up'],
['Heavy traffic, day and night','9. Running your own model','Idle hours and staff time']],[40,28,32])}
<h2>Before you choose any of them</h2>
<ul><li><b>Does this step need a model at all?</b> A rule, a search or a form can be free, and is right every time.</li>
<li><b>Is it worth your time?</b> Two weeks of work to save $200 a month pays back in years.</li>
<li><b>Would a newer model do it for less?</b> Prices fall. Test the current small models before you build anything.</li></ul>
<div class="call"><b>Set a spending limit today.</b> It saves nothing on a normal day, but it stops a loop that runs all night from becoming next month’s problem.</div>""",'Find your saving')

# ---------- 4 before you cut
p0=PRICES['models'][WORK['model']]; R=WORK['requests']
parts=[R*WORK['fixed_tokens']*p0['input']/1e6,R*WORK['variable_tokens']*p0['input']/1e6,R*WORK['output_tokens']*p0['output']/1e6]
assert [round(v) for v in parts]==[7200,1800,3000] and round(BASE['bill'])==12000
page(f"""<h1 id="base">Before you cut anything</h1>
<p class="lead">Spend an hour on where the money goes before you spend a week on saving it. The biggest line in the bill is often not the one people argue about.</p>
{fig('Where $12,000 a month goes in an invented help assistant',chart(dict(title='Monthly bill by part',labels=['Instructions, tools, examples','Question and documents','Answers'],series=['Dollars'],values=[parts],hi=[0],unit='',pre='$',max=9000),left=200,width=390),f'Calculated by this playbook: {R:,} requests, each with {WORK["fixed_tokens"]:,} fixed, {WORK["variable_tokens"]:,} variable and {WORK["output_tokens"]} output tokens, at the list prices of Claude Opus 5.6.')}
<p>Here, 60% of the bill is the same text, sent {R:,} times. Shortening the answers would miss the point. Caching the instructions would not.</p>
<h2>What to record for every request</h2>
{table(['Record','Why','Typical surprise'],[
['Which feature and which customer','You can only fix what you can name','One feature is most of the bill'],
['Tokens in, tokens from the cache, tokens out','Each has a different price','Nothing is read from the cache'],
['Model and reasoning setting','Defaults change with new versions','A test setting is still on in production'],
['Number of steps and retries','Agents resend the whole conversation at every step','A few runs cost as much as all the others'],
['Whether the task was solved','Without it, you cannot tell a saving from a loss','Nobody records it']],[33,35,32])}
<h2>Agents need special care</h2>
<p>An agent sends its growing conversation again at every step. A 40-step task sends its first message 40 times, so the cost without caching grows much faster than the number of steps.<sup>3</sup> Limit the steps, shorten old tool results, and turn on prompt caching before anything else.</p>
<p>Look at the most expensive runs, not at the average. In one test of 20 research problems by Anthropic, two of them used 43% of the money.<sup>3</sup></p>
<div class="call"><b>Words you will see throughout.</b> An <b>eval</b> is a test for an AI system: a set of inputs, and a way to decide whether each output is good enough. <b>Input tokens</b> are what the model reads, <b>output tokens</b> what it writes, including its reasoning. A task is <b>solved</b> when it passes your eval. A <b>point</b> is one percentage point: from 90% to 87% is three points.</div>
<p class="small">The list of what to record is this playbook’s recommendation.</p>""",'Before you cut anything')

# ---------- 5 to 13, one page each
for a in A:
    page(f"""<div class="arch"><div class="kick">{a['where']}</div>"""+h1(a['n'],a['name'])+f"""
<p class="lead">{a['lead']}</p>
{fig(a['tag'],diagram(a))}
<div class="two wide"><div><h2>How it works</h2><ol>{''.join(f'<li>{t}</li>' for t in a['how'])}</ol></div>
<div><h2>Worth it when</h2>{ul(a['use'])}<h2>Not worth it when</h2>{ul(a['avoid'])}</div></div>
{pseudo(a['code'])}
{fig(a['chart']['title'],chart(a['chart']),sup(a['chartsrc']))}
<p>{sup(a['evidence'])}</p>
{table(['What goes wrong','What to do'],a['fail'],[38,62])}</div>""",a['name'])

# ---------- 14 side by side
page(f"""<h1 id="side">Side by side</h1>
<p class="lead">Compare the risk column with the saving column. The best first steps are the ones with a high saving and no expected loss.</p>
{table(['Method','Possible saving','Time to try it','Risk to quality','Best for','Main weakness'],[[f"{a['n']}. {a['name']}",a['calls'],a['speed'],a['index'],a['best'],a['weak']] for a in A],[19,16,14,13,19,19],'cmp')}
<p class="small">Typical cases, rated by this playbook. Not measurements.</p>
<h2>If you can only do three things</h2>
{table(['Situation','Start with','Then add'],[
['A chat assistant or help desk','Prompt caching, shorter prompts, shorter answers','A smaller model for simple topics, once you have evals'],
['Reports, labels or imports in bulk','Batching, a smaller model, shorter prompts','Fine-tuning, if one task is most of the work'],
['An agent that takes many steps','Prompt caching, a limit on steps, fewer tools','Low effort first, with failures repeated at a higher one']],[28,38,34])}
<h2>What each one asks of you</h2>
{table(['You need','For','If you do not have it'],[
['A usage report by feature','All nine','Start there. Page 4 says what to record'],
['Evals that notice a small loss','All except 3 and 7','Use 3 and 7 now, and build evals meanwhile'],
['Work that can wait','7','Ask who really needs it right away'],
['People who run servers','8, 9','Let a provider host the model for you']],[30,22,48])}
<p><b>Cheap to undo beats cheap to run.</b> You can switch caching off in a minute. A two-year server contract stays, even if prices halve next spring.</p>""",'Side by side')

# ---------- 15 mislead
page(f"""<h1 id="mis">When a saving is not one</h1>
<p class="lead">The bill goes down and the total cost goes up. These are the usual ways it happens, and a quick test for each.</p>
{table(['What goes wrong','What was found','Quick test'],[
['The cache never works','A 25-token status line at the top of a prompt made every request save the whole conversation again. At the end of the newest message, it did no harm.'+sup('{3}'),'Are cached tokens above zero in the usage report?'],
['Answers are cut off','With a limit of 16,384 output tokens, an agent solved 58% of its tasks. With 64,000 it solved 76%, at the same cost per solved task.'+sup('{3}'),'Count the answers that hit the limit'],
['Reasoning is squeezed out','Asked for very short reasoning without examples, Claude 3.5 Sonnet fell from 90% to 66% on school math.'+sup('{2}'),'Compare the hardest questions separately'],
['The router loses','One commercial router performed 24.7% worse than simply using the best single model.'+sup('{9}'),'Compare it with one model at the same cost'],
['The servers wait','At 1 request a second, tokens cost 24 times more than on a fully busy GPU.'+sup('{14}'),'Divide the monthly cost by the tasks solved'],
['A price step is crossed','Claude Haiku 5.5 costs five times more once a prompt is over 100,000 tokens.'+sup('{7}'),'Look for long requests in the log'],
['The cost moves elsewhere','Agents that solved a similar share of coding tasks differed almost a hundredfold in cost.'+sup('{17}'),'Add up all calls, retries and people']],[21,50,29])}
<h2>Costs that are not on the AI bill</h2>
<p>A cheaper setup can look like a success for months, because someone else pays:</p>
<ul><li><b>Support.</b> More wrong answers mean more people asking for a human.</li>
<li><b>Engineering.</b> Two models, a router and a cache are four things that can fail at night.</li>
<li><b>Trust.</b> People stop using a tool that is often wrong. The bill falls for the worst possible reason.</li></ul>
<div class="call"><b>Watch the number of tasks, too.</b> If the bill drops 30% and the number of solved tasks drops 30%, you have not saved anything. You have become smaller.</div>
<p class="small">Several of these results come from models that have since been replaced, or from a company testing its own models. Use them as reasons to run the quick test, not as forecasts.</p>""",'When a saving is not one')

# ---------- 16 combine
adds=lambda M: sum(1-est(i)['bill']/BASE['bill'] for i in M); tog=lambda M: 1-est(*M)['bill']/BASE['bill']
steps=[('Today',())]; seq=[3,7,2,1,4,6]; names={3:'Prompt caching',7:'Batching',2:'Shorter answers',1:'Shorter prompts',4:'Answer caching',6:'Routing'}
for i in range(len(seq)): steps.append((('+ ' if i else '')+names[seq[i]],tuple(seq[:i+1])))
vals=[est(*M)['bill'] for _,M in steps]
assert (round(adds(ALL)*100),round(tog(ALL)*100),round(tog(SAFE)*100))==(170,90,71)
page(f"""<h1 id="mix">Combine them</h1>
<p class="lead">The methods work well together, but the savings do not add up. Each one works on what the others have left over.</p>
{fig('Monthly bill as methods are added one by one, in the invented example',chart(dict(title='Monthly bill',labels=[n for n,_ in steps],series=['Dollars'],values=[[round(v) for v in vals]],hi=[1,2,3,4,5,6],unit='',pre='$',max=14500),left=140,width=470),'Calculated by this playbook with the example on page 18. The order changes the size of each step, but not the end result.')}
<p>Added up, these six savings would come to <b>{adds(ALL):.0%}</b>, which is impossible. Together they save <b>{tog(ALL):.0%}</b>. The first four, which need no change of model, already save <b>{tog(SAFE):.0%}</b>.</p>
<h2>Pairs that work well</h2>
{table(['Pair','Why it works'],[
['Prompt caching + batching','Both discounts apply together at Anthropic.'+sup('{7}')+' Cache hits are less certain in a batch, so check the usage report.'],
['Shorter prompts + prompt caching','Trim first, then keep the text stable. Every later edit empties the cache once.'],
['Smaller model + repeat on failure','A cheap first try, and a strong second one. You need a check that notices the failure.'],
['Routing + fine-tuning','The router sends one narrow task to its specialist, and the rest to a general model.']],[33,67])}
<h2>Pairs that get in each other’s way</h2>
{table(['Pair','Why to be careful'],[
['Routing + prompt caching','Each model has its own cache. A conversation that switches models pays full price again.'],
['Rewritten prompts + prompt caching','A tool that compresses each prompt differently also changes the opening text each time.'],
['Own servers + answer caching','Fewer requests save nothing if the machine costs the same. Use the free time for batch work.'],
['Several risky methods at once','Small losses add up: one point here and two there. Test the whole setup, not only its parts.']],[33,67])}
<div class="call"><b>Change one thing at a time.</b> If you switch the model, the prompt and the cache in one release, and the score falls, you will not know which one to undo.</div>""",'Combine them')

# ---------- 17 cost per solved task
save5=BASE['bill']-est(5)['bill']; costs=[.05,.25,1,5,20]
can=lambda c: 100*save5/(R*c)
assert [round(can(c),1) for c in costs]==[40,8,2,.4,.1]
page(f"""<h1 id="stat">Cost per solved task</h1>
<p class="lead">The price of a token says little. What matters is what you pay for a task that is done properly, including the attempts that failed and the cost of putting them right.</p>
<pre class="code">total cost        = AI bill + failed tasks × cost of a failure
cost per solved   = total cost / solved tasks
points you can lose = 100 × monthly saving / (requests × cost of a failure)</pre>
<h2>How much quality can you give up?</h2>
<p>In the invented example, a smaller model saves {usd(save5)} a month on {R:,} requests. This is how far the share of solved tasks may fall before that saving is gone:</p>
{fig('Points of quality you can lose, by the cost of one failure',chart(dict(title='Points you can lose',labels=['5 cents: try again','25 cents: a second model','$1: a short human check','$5: a support case','$20: a specialist'],series=['Points'],values=[[can(c) for c in costs]],hi=[2],unit='',dp=1,max=48),left=190,width=400),'Calculated by this playbook. The costs of a failure are examples, not measurements.')}
<p><b>If a failure costs a dollar, two points are enough to lose everything you saved.</b> If it costs twenty, you could not even measure the loss that would do it. Where failures are expensive, the best model is often the cheapest one.</p>
<h2>A more expensive token can be the cheaper one</h2>
<p>Better models may need fewer steps and fewer retries. Anthropic compared two of its models on coding tasks:<sup>3</sup></p>
{table(['Model and setting','Price of output','Tasks solved','Cost per solved task'],[
['Claude Sonnet 5.5, high effort','$10 per million','87.6%','$0.11'],
['Claude Opus 5.5, low effort','$20 per million','87.4%','$0.12'],
['Claude Opus 5.5, medium effort','$20 per million','92.8%','$0.22']],[37,22,19,22],'num')}
<p class="small">Vendor measurement on part of SWE-bench Pro, 2026. The cost counts tokens only, not what a failure costs you.</p>
<p>Twice the token price came to about 7% more per solved task, because the larger model at low effort used fewer tokens. Going from 87% to 93% then cost almost twice as much. Whether that is worth it depends on the chart above.</p>
<h2>How to find your cost of a failure</h2>
<ul><li><b>Follow ten failures.</b> Who noticed, what did they do, and how long did it take?</li>
<li><b>Use a range.</b> A low and a high guess are enough. Often both lead to the same decision.</li>
<li><b>Keep serious mistakes separate.</b> A wrong dose or a leaked file is not a cost to average. It is a reason to block the change.</li></ul>""",'Cost per solved task')

# ---------- 18 example
rows=[]
for i in range(1,10):
    r=est(i); d=r['total']-BASE['total']; pt=100*(BASE['solved']-r['solved'])
    rows.append([f'{i}. {A[i-1]["name"]}',usd(r['bill']),f'{1-r["bill"]/BASE["bill"]:.0%}',f'{pt:.1f}',f'{cost.points_you_can_lose(WORK,BASE["bill"]-r["bill"]):.1f}',('+' if d>0 else '−')+usd(abs(d))])
r6=est(*ALL); rs=est(*SAFE)
assert [round(est(i)['bill']) for i in (3,5,6,9)]==[6024,6000,5025,7580] and round(est(5)['total']-BASE['total'])==3000 and round(est(9)['total']-BASE['total'])==7580
page(f"""<h1 id="ex">A worked example</h1>
<p class="lead">An invented help assistant answers {R:,} questions a month for {usd(BASE['bill'])}, and solves 90% of them. The calculator in the repository shows what each method would do.</p>
<pre class="code">git clone https://github.com/seyhunak/ai-cost-playbook && cd ai-cost-playbook
python3 src/example/cost.py          <i># offline, needs only Python 3.9 or later</i></pre>
{table(['Method','AI bill','Saved','Points lost (assumed)','Points you can lose','Total cost, change'],rows,[29,13,11,16,15,16],'num')}
<p class="small">Total cost is the bill plus $1.00 for every task that is not solved. A minus sign means you are better off.</p>
<h2>What to notice</h2>
<ul><li><b>Two methods cut the bill and still lose money.</b> The smaller model halves the bill, but three points of quality cost more than that. Own servers lose even more.</li>
<li><b>Prompt caching saves as much as the smaller model,</b> without the risk. That is why it comes first.</li>
<li><b>Routing has the largest saving,</b> but it rests on a guess: that it costs only one point. At 2.3 points, the gain is gone.</li></ul>
<h2>Together</h2>
{table(['Combination','AI bill','Saved','Solved','Total cost, change'],[
['1, 2, 3, 7: same model throughout',usd(rs['bill']),f"{1-rs['bill']/BASE['bill']:.0%}",f"{rs['solved']:.1%}",'−'+usd(BASE['total']-rs['total'])],
['1, 2, 3, 4, 6, 7: everything that fits',usd(r6['bill']),f"{1-r6['bill']/BASE['bill']:.0%}",f"{r6['solved']:.1%}",'−'+usd(BASE['total']-r6['total'])]],[40,14,12,14,20],'num')}
<p>The second row has a bill of {usd(r6['bill'])} instead of {usd(rs['bill'])}, and is still the worse choice. The lowest bill is not the lowest cost.</p>
<h2>Use it with your own numbers</h2>
<ol><li>Copy <b class="m">workload.json</b>, and fill in your tokens, traffic and cost of a failure.</li>
<li>Check <b class="m">prices.json</b>. It holds list prices from 23 December 2026, and prices change often.</li>
<li>Replace every “points lost” with a result from your own evals. Until then, look at the points you can lose.</li></ol>
<p class="small">What this example is not: the traffic, the quality losses, the hit rates and the costs of servers and staff were invented for this playbook. Only the token prices are real. It assumes that small quality losses simply add up, leaves out the work of building and running a cache or a router, and treats cache hits in batches like any others. Different numbers can reverse the ranking.</p>""",'A worked example')

# ---------- 19 plan
st=[('Measure','Bill by feature'),('Free savings','Caching, batching'),('Trim','Prompts, answers'),('Cheaper model','Checked by evals'),('Own it','Only if it pays')]
s=''
for i,(t,b) in enumerate(st):
    x=i*137; o=i in (2,3,4); s+=box(x,4,126,58,f'<b>{t}</b><br>{b}',HUS if o else AGS,HU if o else AG,'s')+(ln(x+126,33,x+137,33) if i<4 else '')
s+=path('M611 62V88H63V62')+tx(337,104,'New prices and new models: start again','middle',12,MUT)
page(f"""<h1 id="plan">Cut in this order</h1>
<p class="lead">Easy and safe first, hard and permanent last. Many teams can stop after the third step for a while.</p>
{fig('From a first look at the bill to your own model',svg(110,s,'Measure the bill by feature, take free savings from caching and batching, trim prompts and answers, move to a cheaper model checked by evals, and own the model only if it pays. Start again when prices or models change.'))}
{table(['Step','Done when','Common mistake'],[
['1. Measure','You know the cost and the solved tasks for each feature','Looking only at the monthly total'],
['2. Free savings','Most of the repeated text is read from the cache, and nobody waits for a batch','Assuming the cache works without checking it'],
['3. Trim','Prompts have a token limit, and answers have a stated length','Cutting without an eval'],
['4. Cheaper model','Smaller models or routing pass your evals at a lower cost per solved task','Comparing prices per token'],
['5. Own it','Fine-tuning or your own servers win after a trial with real traffic','Leaving out idle hours and staff']],[18,48,34])}
<h2>Is it worth the work?</h2>
<p>Divide the cost of the work by the monthly saving. As a starting point:</p>
{table(['Pays back in','Do this'],[
['Less than a month','Do it now'],
['One to six months','Do it, if the traffic is stable and the quality holds'],
['More than six months','Wait. A price change or a new model may do it for you']],[30,70])}
<h2>Signs that it works</h2>
<div class="two"><div>{ul(['The cost per solved task falls, not only the bill','You can name the three most expensive features'])}</div><div>{ul(['A runaway loop is stopped by a limit, not by a person','A new model can be priced and tested in a day'])}</div></div>
<div class="call"><b>When a new model or a new price list arrives, start again from step one.</b> Something you built to save money last year, such as a router or a tuned model, may now cost more than the simple solution. Remove it.</div>
<p class="small">This order, the tables and the time limits are this playbook’s recommendations, not findings from the cited sources.</p>""",'Cut in this order')

# ---------- 20 checklist
ck=lambda t,L: f'<h2>{t}</h2><ul class="ck">'+''.join(f'<li>{x}</li>' for x in L)+'</ul>'
page(f"""<h1 id="ck">Checklist</h1>
<p class="lead">Print this page. An open box under “Before you lower quality” matters more than any new method.</p>
<div class="two"><div>
{ck('Know the bill',['Cost is recorded by feature','Input, cached and output tokens are separate','Retries and agent steps are counted','Solved tasks are recorded too','There is a spending limit and an alert'])}
{ck('Free savings',['What never changes comes first in the prompt','No date, name or random order near the top','Cached tokens are above zero','Work that can wait goes into a batch','Missing batch results are sent again'])}
{ck('Prompts and answers',['Unused tools and old rules are gone','The prompt has a token limit','The length of the answer is stated','Few answers hit the maximum length'])}
</div><div>
{ck('Before you lower quality',['Evals cover common and rare cases','You know what a failure costs','You know how many points you can lose','Hard cases are scored separately','There is a fast way back'])}
{ck('Before you add a system',['It beats one good model at the same cost','Saved answers cannot reach the wrong person','Saved answers have an end date','Idle hours and staff are in the calculation','It pays back within six months'])}
{ck('Every three months',['Check the prices again','Test the newest small models','Look at the ten most expensive requests','Remove a saving that no longer pays'])}
</div></div>
<div class="call"><b>Our decision rule:</b><div class="card"><span>A failed task costs us</span><span>We accept a loss of at most</span><span>Who decides</span></div></div>""",'Checklist')

# ---------- 21 sources
ax='https://arxiv.org/abs/'; cl='https://platform.claude.com/docs/en/'; oa='https://developers.openai.com/api/docs/'
src=[('H. Jiang and others, LLMLingua: Compressing Prompts for Accelerated Inference, 2023. Table 2. Authors testing their own tool.',ax+'2310.05736'),
('S. Xu and others, Chain of Draft: Thinking Faster by Writing Less, 2025. Table 5.',ax+'2502.18600'),
('Anthropic, Optimizing for cost and intelligence, 2026. An AI vendor testing its own models.',cl+'about-claude/models/optimizing-for-cost-and-intelligence'),
('E. Lumer and others, Don’t Break the Cache, PwC, 2026. Table 1.',ax+'2601.06007'),
('S. Regmi and C. P. Pun, GPT Semantic Cache, 2024. Authors testing their own tool.',ax+'2411.05276'),
('L. G. Schroeder and others, vCache: Verified Semantic Prompt Caching, ICLR 2026. Authors testing their own tool.',ax+'2502.03771'),
('Anthropic, Pricing. Read on 23 December 2026.',cl+'about-claude/pricing'),
('I. Ong and others, RouteLLM: Learning to Route LLMs with Preference Data, ICLR 2025. Tables 1 to 3. Authors testing their own tool.',ax+'2406.18665'),
('H. Li and others, LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing, 2026.',ax+'2601.07206'),
('OpenAI, Batch API guide. Read in December 2026.',oa+'guides/batch'),
('OpenAI, Background mode guide, completion windows. Read in December 2026.',oa+'guides/background'),
('Anthropic, Batch processing. Read in December 2026.',cl+'build-with-claude/batch-processing'),
('J. Zhao and others, LoRA Land: 310 Fine-tuned LLMs that Rival GPT-4, 2024. By Predibase, which sells fine-tuning.',ax+'2405.00732'),
('C. Patil, Beyond Per-Token Pricing, 2026. Table 3.',ax+'2606.11690'),
('G. Pan and others, A Cost-Benefit Analysis of On-Premise Large Language Model Deployment, 2025. Table IV.',ax+'2509.18101'),
('Anthropic, Prompt caching. Read in December 2026.',cl+'build-with-claude/prompt-caching'),
('S. Kapoor and others, AI Agents That Matter, 2024.',ax+'2407.01502')]
page(f"""<h1 class="plain" id="src">Sources</h1><ol class="src">"""+''.join(f'<li>{t}<br><a href="{u}">{u.replace("https://","").rstrip("/")}</a></li>' for t,u in src)+"""</ol>
<p class="small">Sources were consulted in December 2026, in the sections used here. Several are preprints, and many tested models that have since been replaced. They use different tests, so do not compare numbers across pages. Anthropic and OpenAI sell AI models. Prices are standard list prices in US dollars, and change often.</p>
<p class="small">The grouping, the ratings, the thresholds, the order of steps and the checklists are this playbook’s recommendations, not findings from these sources. The pseudocode on pages 5 to 13 is illustrative and has not been run. The calculator on page 18 has been run and tested, with an invented workload. This playbook was written with the help of Anthropic’s Claude, and its example uses Anthropic’s prices.</p>
<p class="small"><b>Not affiliated.</b> This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named in it. Names and trademarks belong to their owners. Nothing here is financial advice.</p>""",'Sources')

CSS=f'''
@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:14px/1.5 "Source Sans 3",sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
.page{{width:794px;height:1122.5px;position:relative;overflow:hidden;break-after:page;background:#fff}}.page:last-child{{break-after:auto}}
.body{{position:absolute;left:60px;right:60px;top:56px;height:1000px}}
footer{{position:absolute;left:60px;right:60px;bottom:28px;display:grid;grid-template-columns:1fr 1fr 1fr;font-size:11.3px;color:{MUT}}}footer span:nth-child(2){{text-align:center}}footer span:last-child{{text-align:right;font-weight:600;color:{INK}}}
h1,h2{{font-family:Archivo,sans-serif;text-wrap:balance}}h1{{font-size:31px;line-height:1.12;font-weight:700;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:16.5px;line-height:1.25;font-weight:650;margin:16px 0 5px}}h2.first{{margin-top:0}}
p{{margin:0 0 9px;text-wrap:pretty}}.lead{{font-size:17px;line-height:1.42;color:#333d50;margin-bottom:13px}}
ul,ol{{margin:0 0 9px;padding-left:18px}}li{{margin-bottom:4px}}sup{{font-size:9px;line-height:0;color:{MUT};margin-left:1px}}
.small,.cap{{font-size:11.6px;line-height:1.42;color:{MUT}}}
figure{{margin:14px 0 13px}}.ft{{font-weight:700;font-size:13.4px;margin-bottom:9px}}.cap{{margin-top:6px}}svg{{display:block;font-family:"Source Sans 3"}}
.fo{{display:flex;align-items:center;justify-content:center;text-align:center;font-size:11.5px;line-height:1.2;color:{INK}}}.fo.b{{font-weight:600;font-size:12px}}.fo.l{{justify-content:flex-start;text-align:left;font-size:12.4px;padding:0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.6px;line-height:1.36;margin:8px 0 12px}}
thead th{{text-align:left;font-weight:700;vertical-align:bottom;border-bottom:1.6px solid {INK};padding:4px 10px 5px 0}}
tbody th,td{{text-align:left;vertical-align:top;padding:4.6px 10px 4.6px 0;border-bottom:1px solid {LINE}}}tbody th{{font-weight:650}}
.num td,.num thead th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}.num tbody th{{font-weight:400}}
.raci td,.raci thead th:not(:first-child){{text-align:center;padding-right:0}}
.chip{{display:inline-block;font-size:11px;line-height:1;padding:4px 7px;border-radius:4px;border:1px solid {HU};background:#fff}}.chip.h{{background:{HU};color:#fff;font-weight:700}}.chip.g{{background:{AG};border-color:{AG};color:#fff;font-weight:600}}.chip.c{{border-color:transparent;color:{MUT};padding:4px 0}}
.call{{background:{SOFT};border-radius:6px;padding:11px 15px;margin:13px 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px}}
pre{{font:11px/1.45 "JetBrains Mono",monospace;background:{SOFT};border-radius:6px;padding:11px 13px;margin:0 0 8px;white-space:pre}}
.key{{display:flex;gap:18px;margin:4px 0 8px;font-weight:600}}.key i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}}
.rules li{{margin-bottom:7px}}.rules li::marker{{font-weight:700}}
nav a{{display:flex;justify-content:space-between;color:{INK};text-decoration:none;padding:5px 0;border-bottom:1px solid {LINE}}}nav a span:last-child{{font-variant-numeric:tabular-nums;color:{MUT}}}
.ck{{list-style:none;padding:0}}.ck li{{padding-left:22px;position:relative}}.ck li::before{{content:"";position:absolute;left:0;top:4px;width:11px;height:11px;border:1.4px solid {INK};border-radius:2px}}
.src{{font-size:12px;line-height:1.4}}.src a{{color:{AG};text-decoration:none}}
.cover{{background:{AG};color:#fff}}.cover svg{{position:absolute;inset:0}}.ct{{position:absolute;left:60px;top:72px;width:660px}}.ct h1{{font-size:74px;line-height:.96;letter-spacing:-.035em;font-weight:750;margin-bottom:22px}}.ct p{{font-size:21px;line-height:1.35;max-width:520px}}
.cb{{position:absolute;left:60px;right:60px;bottom:44px;display:flex;gap:26px;font-size:14px;align-items:center}}.cb .r{{margin-left:auto}}.cb .d{{display:inline-block;width:11px;height:11px;background:{HU};transform:rotate(45deg);margin-right:9px}}.cb .o{{display:inline-block;width:12px;height:12px;border:3px solid #fff;border-radius:50%;margin-right:8px;vertical-align:-1px}}
'''
CSS+=f'''.fo.w{{color:#fff}}.fo.m,b.m{{font-family:"JetBrains Mono",monospace;font-size:11.5px}}code{{font:.88em "JetBrains Mono",monospace}}pre,code,.fo.m,b.m{{font-variant-ligatures:none}}pre i{{font-style:normal;color:{MUT}}}.code{{font-size:10.6px;line-height:1.42}}'''
CSS+=f'''.fo.s{{font-size:11.6px;line-height:1.25}}.n{{font-weight:400;font-size:11.6px;color:{MUT}}}.plain tbody th{{font-weight:400}}
.stat{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px;margin:4px 0 12px}}.stat div{{display:flex;gap:16px;align-items:center}}.stat b{{font:700 46px/1 Archivo;color:{AG};letter-spacing:-.03em}}
.cases{{font-size:12.4px}}.run{{font-size:11.7px;line-height:1.33}}.run td,.run tbody th{{padding-right:12px}}.tight a{{padding:3.6px 0;font-size:13.2px}}h2+.ck li{{margin-bottom:3px}}
.cb .b{{display:inline-block;width:5px;height:15px;background:#fff;margin-right:10px;vertical-align:-2px}}
.card{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 18px;margin-top:10px}}.card span{{border-bottom:1.2px solid {S1};padding-bottom:20px;font-size:12px;color:{MUT}}}a{{color:{AG}}}'''
CSS+=f""".kick{{font:650 12.5px Archivo;color:{AG};margin-bottom:4px}}.wrap{{flex-wrap:wrap;gap:6px 16px}}.wide{{grid-template-columns:1.25fr 1fr}}.two h2:first-child{{margin-top:4px}}.key i{{border-radius:3px}}
.cmp{{font-size:12.2px}}.cmp td,.cmp tbody th{{padding-top:5px;padding-bottom:5px}}.tight h2{{margin-top:9px}}.tight h2:first-child{{margin-top:12px}}.tight a{{padding:2.1px 0;font-size:13px}}
.arch h1{{margin-bottom:9px}}.arch .lead{{margin-bottom:10px}}.arch figure{{margin:10px 0 9px}}.arch li{{margin-bottom:2px}}.arch h2{{margin:10px 0 3px}}.arch td,.arch tbody th{{padding-top:3.6px;padding-bottom:3.6px}}.arch table{{margin:5px 0 0}}.arch .cap{{margin-top:4px}}.arch p{{margin-bottom:4px}}.arch pre{{margin:0}}.arch ul,.arch ol{{margin-bottom:4px}}.arch .ft{{margin-bottom:7px}}
.cb .d{{transform:none;border-radius:3px;width:18px}}.two ul{{margin-bottom:4px}}.two li{{margin-bottom:3px}}"""
os.makedirs('build',exist_ok=True)
open('build/playbook.html','w',encoding='utf-8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The AI cost playbook</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..800&family=Source+Sans+3:wght@400..700&family=JetBrains+Mono:wght@400;700&display=block" rel="stylesheet"><style>{CSS}</style></head><body>'+''.join(P)+'</body></html>')
