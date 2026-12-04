#!/usr/bin/env python3
"""Generate packages/arc_shots/src/w4b_px.pion: each Wave 4B chart in a frame the size of its reference preview,
with the demo card, words and switches where the reference lays them out and the demo's data, from the scenes
scripts/capture_uiarc_scene.mjs keeps in ~/.cache/invar-arc-ref/<slug>/scene.json. Standard library only.

  python3 scripts/gen_w4b_px.py
"""
import json, re
import os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF=os.path.join(os.path.expanduser('~'), '.cache', 'invar-arc-ref')
def scene(s): return json.load(open(os.path.join(REF, s, 'scene.json')))
class _Lay(dict):
    def __missing__(self, s):
        v=scene(s)['layout']; self[s]=v; return v
lay=_Lay()
def ref(s): return scene(s)['data']
def num(s):
    s=s.replace('−','-').replace(',','').replace('$','').replace('%','').replace('+','').strip()
    m=re.match(r'^(-?[\d.]+)\s*([KMB]?)',s)
    if not m: return 0.0
    v=float(m.group(1)); k=m.group(2)
    return v*{'':1,'K':1e3,'M':1e6,'B':1e9}[k]
def S(s): return json.dumps(s, ensure_ascii=False)
def D(v): 
    r=repr(float(v))
    return r if ('e' not in r) else ('%.1f'%v)
def arr(xs): return '['+', '.join(xs)+']'
order=['line-chart','bar-chart','donut-chart','streamgraph','brush-chart','waffle-chart','slope-chart','sparkline','gauge','activity-heatmap','ridgeline','treemap','split-bar','beeswarm','sunburst','sankey-flow','funnel-chart','radar-chart','realtime-stream','race-bar-chart']

def ink_of(c):
    if '162' in c: return 3
    if '0.46' in c: return 1
    if '0.59' in c: return 2
    return 0

def frame_code(slug):
    L=lay[slug]
    out=[]
    groups=[]
    seen=set()
    for g in L['groups']:
        if g['items'] and abs(g['r'][3]-40)<0.6:
            key=tuple(i['t'] for i in g['items'])
            if key in seen: continue
            seen.add(key); groups.append(g)
    def inside(r, g):
        return r[0]>=g[0]-1 and r[1]>=g[1]-1 and r[0]+r[2]<=g[0]+g[2]+1 and r[1]+r[3]<=g[1]+g[3]+1
    fig=L['figure']
    if L['card']:
        x,y,w,h=L['card']
        out.append(f'  w4b_card(f, {D(x)}, {D(y)}, {D(w)}, {D(h)})')
    for g in groups:
        x,y,w,h=g['r']
        opts=arr(['(%s, %s, %s)'%(S(i['t']),D(i['r'][0]-x),D(i['r'][2])) for i in g['items']])
        on=[k for k,i in enumerate(g['items']) if i['on']]
        out.append(f'  w4b_segments(f, {D(x)}, {D(y)}, {D(w)}, {opts}, {on[0] if on else 0})')
    for sw in L['switches']:
        x,y,w,h=sw['r']
        out.append(f'  w4b_switch(f, {D(x)}, {D(y)}, {"true" if sw["on"] else "false"})')
    for t in L['texts']:
        if fig is None:
            break
        r=t['r']
        if any(inside(r,g['r']) for g in groups): continue
        if fig and inside(r, fig): continue
        if not t['t'].strip(): continue
        out.append(f'  w4b_say(f, {D(r[0])}, {D(r[1])}, {D(r[3])}, {S(t["t"])}, {D(t["fs"])}, {t["fw"]}, {ink_of(t["c"])})')
    return out

charts={}
# ---- line
charts['line-chart']='''<arc::LineChart in={b} label="Trial signups" data={px_line_data()} series={[arc::line_series("signups", "This period"), arc::line_series("previous", "Previous period", dashed=true)]} />'''
charts['bar-chart']='''{
      let vals = [46.0, 58.0, 24.0, 41.0, 86.0, 67.0, 18.0]
      let names = ["Tue, Sep 15", "Wed, Sep 16", "Thu, Sep 17", "Fri, Sep 18", "Sat, Sep 19", "Sun, Sep 20", "Today, Sep 21"]
      let ax = ["T", "W", "T", "F", "S", "S", "M"]
      let data : Array[arc_charts::ArcBarDatum] = []
      for i, v in vals {
        data.push(arc::bar_datum("d\\{i}", names[i], v, axis_label=ax[i]))
      }
      let _ = arc::BarChart(b, label=.Is("Active minutes"), period=.Is("Sep 15–21, 2026"), unit="min", data=.Is(data), format_value=fn(v : Double) -> String { arc_charts::fmt_grouped(v) })
    }'''
charts['donut-chart']='''{
      let data = [arc::donut_datum("search", "Search", 16840.0), arc::donut_datum("direct", "Direct", 8120.0), arc::donut_datum("news", "Newsletter", 5260.0), arc::donut_datum("ref", "Referrals", 6430.0), arc::donut_datum("social", "Social", 2910.0), arc::donut_datum("pod", "Podcasts", 640.0), arc::donut_datum("partners", "Partners", 410.0)]
      let _ = arc::DonutChart(b, label=.Is("Visits by source"), unit="visits", total_label="Visits", data=.Is(data))
    }'''
# streamgraph
t=ref('streamgraph')['tables'][0]
keys=[h.lower().replace(' ','_') for h in t[0][1:]]
rows=[]
for r in t[1:]:
    lab=r[0]
    m=re.search(r'of (\w+) (\d+)',lab)
    ax=''
    if m and int(m.group(2))<=7: ax=m.group(1)
    vals=', '.join('(%s, %s)'%(S(keys[k]),D(num(v))) for k,v in enumerate(r[1:]))
    rows.append('arc::line_datum(%s, %s, [%s], axis_label=%s)'%(S('w%d'%len(rows)),S(lab),vals,S(ax)))
charts['streamgraph']='''{
      let data = %s
      let series = %s
      let _ = arc::Streamgraph(b, label=.Is("Support tickets by topic"), unit="tickets", data=.Is(data), series=.Is(series))
    }'''%(arr(rows), arr(['arc::stream_series(%s, %s)'%(S(k),S(h)) for k,h in zip(keys,t[0][1:])]))
# brush: 90 days in the table; the history before it synthesised for the strip
t=ref('brush-chart')['tables'][0]
vals=[num(r[1]) for r in t[1:]]
charts['brush-chart']='''{
      let recent = %s
      let data : Array[arc_charts::ArcTimePoint] = []
      let t0 = arc_charts::date_ms(2026, 6, 23)
      // the year before the table's ninety days, a gentle climb with the same weekly rhythm (the reference's history is not published)
      for i in 0..<275 {
        let k = 275 - i
        let base = recent[i %% 7] * (0.55 + 0.45 * i.to_double() / 275.0)
        data.push(arc::time_point(t0 - k.to_double() * arc_charts::day_ms, base))
      }
      for i, v in recent {
        data.push(arc::time_point(t0 + i.to_double() * arc_charts::day_ms, v))
      }
      let _ = arc::BrushChart(b, label=.Is("Daily active users"), unit="users", data=.Is(data), default_range=(t0, t0 + 89.0 * arc_charts::day_ms))
    }'''%arr([D(v) for v in vals])
# waffle
t=ref('waffle-chart')['tables'][0]
shapes={'Nuclear':'.Round','Gas':'.Framed','Other':'.Round'}
items=[]
for r in t[1:]:
    sh=shapes.get(r[0],'.Square')
    items.append('arc::waffle_category(%s, %s, %s, shape=%s)'%(S(r[0].lower().replace(' ','-')),S(r[0]),D(num(r[1])),sh))
charts['waffle-chart']='''{
      let _ = arc::WaffleChart(b, label=.Is("Electricity generation, 2023"), unit="TWh", data=.Is(%s))
    }'''%arr(items)
t=ref('slope-chart')['tables'][0]
items=['arc::slope_item(%s, %s, %s, %s)'%(S(r[0].lower().replace(' ','-')),S(r[0]),D(num(r[1])),D(num(r[2]))) for r in t[1:]]
charts['slope-chart']='''{
      let _ = arc::SlopeChart(b, label=.Is("Conversion by channel"), start_label=.Is("Q1"), end_label=.Is("Q2"), highlight_key="email", data=.Is(%s), format_value=fn(v : Double) -> String { arc_charts::fmt_fixed(v, 1) + "%%" })
    }'''%arr(items)
charts['sparkline']='''{
      let _ = arc::Sparkline(b, label=.Is("Daily active users"), data=.Is([2318.0, 2402.0, 2376.0, 2451.0, 2433.0, 2390.0, 2486.0]), labels=.Is(["Sep 15", "Sep 16", "Sep 17", "Sep 18", "Sep 19", "Sep 20", "Sep 21"]), value=.Is("2,486"), change=.Is("+7.2%"), tone=.Success, width=360.0, height=99.0)
    }'''
charts['gauge']='''{
      let _ = arc::Gauge(b, label=.Is("Workspace health"), value=.Is(72.0), detail=.Is("14 of 20 checks passing"), thresholds=[arc::gauge_band(0.0, .Danger, "At risk"), arc::gauge_band(40.0, .Warning, "Needs work"), arc::gauge_band(70.0, .Success, "Healthy")])
    }'''
# heatmap
labs=[l[2] for l in ref('activity-heatmap')['labels'] if l[1]=='gridcell']
months={m:i+1 for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
days=[]
for l in labs:
    m=re.match(r'(No|[\d,]+) contributions?, \w+, (\w+) (\d+), (\d+)',l)
    if not m: continue
    c=0 if m.group(1)=='No' else int(m.group(1).replace(',',''))
    days.append((int(m.group(4)),months[m.group(2)],int(m.group(3)),c))
days.sort()
charts['activity-heatmap']='''{
      let counts = %s
      let days : Array[arc_charts::ArcDay] = []
      let t0 = arc_charts::date_ms(%d, %d, %d)
      let two = fn(n : Int) -> String { if n < 10 { "0" + n.to_string() } else { n.to_string() } }
      for i, c in counts {
        let (y, m, d) = arc_charts::ymd_of(t0 + i.to_double() * arc_charts::day_ms)
        days.push(arc::activity_day(y.to_string() + "-" + two(m) + "-" + two(d), c))
      }
      let _ = arc::ActivityHeatmap(b, label=.Is("Contributions in 2025"), period=.Is("2025"), days=.Is(days), actions=fn(h : view::View) -> Unit {
        // room for the demo's year switch (drawn by the frame where the reference has it)
        let _ = h.box(fn(sp : view::View) -> Unit { let _ = sp.size(180.0, 40.0) })
      })
    }'''%(arr([D(d[3]) for d in days]), days[0][0], days[0][1], days[0][2])
# ridgeline
t=ref('ridgeline')['tables'][0]
ser=[]
for r in t[1:]:
    med,q1,q3,lo,hi,n=num(r[1]),num(r[2]),num(r[3]),num(r[4]),num(r[5]),int(num(r[6]))
    ser.append('px_ridge(%s, %s, %s, %s, %s, %s, %d)'%(S(r[0]),D(lo),D(q1),D(med),D(q3),D(hi),n))
charts['ridgeline']='''{
      let _ = arc::Ridgeline(b, label=.Is("Daily highs"), unit="°", domain=(-10.0, 40.0), series=.Is(%s))
    }'''%arr(ser)
# treemap
t=ref('treemap')['tables'][0]
tree={}
for r in t[1:]:
    path=[p.strip() for p in r[0].split('/')]
    node=tree
    for p in path:
        node=node.setdefault(p,{})
    node['__v']=num(r[1]); node['__c']=num(r[3])
def emit(name,node,prefix):
    kids=[k for k in node if not k.startswith('__')]
    nid=(prefix+'/'+name).strip('/').lower().replace(' ','-')
    if not kids:
        return 'arc::tree_leaf(%s, %s, %s, color=%s)'%(S(nid),S(name),D(node.get('__v',0)),D(node.get('__c',0)))
    return 'arc::tree_branch(%s, %s, %s)'%(S(nid),S(name),arr([emit(k,node[k],nid) for k in kids]))
charts['treemap']='''{
      let _ = arc::Treemap(b, label=.Is("ARR"), color_label="Growth", format_color=fn(v : Double) -> String { "+" + arc_charts::fmt_grouped(v) + "%%" }, format_value=fn(v : Double) -> String { if v >= 1.0e6 { "$" + arc_charts::fmt_grouped(v / 1.0e6, decimals=1, keep_zeros=true) + "M" } else { "$" + arc_charts::fmt_compact(v) } }, height=420.0, data=.Is(arc::tree_branch("all", "All regions", %s)))
    }'''%arr([emit(k,tree[k],'') for k in tree])
lb=[l[2] for l in ref('split-bar')['labels'] if l[0]=='BUTTON']
segs=[]
for l in lb:
    name,share=l.rsplit(', ',1)
    segs.append('arc::split_segment(%s, %s, %s)'%(S(name.lower().replace(' ','-')),S(name),D(round(num(share)/100*99300))))
charts['split-bar']='''{
      let _ = arc::SplitBar(b, title=.Is("Traffic by source"), description=.Is("Sessions on northwind.shop"), unit="sessions", segments=.Is(%s))
    }'''%arr(segs)
t=ref('beeswarm')['tables'][0]
cat={'Enterprise':'enterprise','Mid-market':'mid','Self-serve':'self'}
its=[]
for i,r in enumerate(t[1:]):
    its.append('arc::swarm_item(%s, %s, %s, [("mrr", %s), ("seats", %s), ("months", %s)])'%(S('c%d'%i),S(r[0]),S(cat.get(r[1],r[1])),D(num(r[2])),D(num(r[3])),D(num(r[4]))))
charts['beeswarm']='''{
      let metrics = [arc::swarm_metric("mrr", "MRR", log=true, format=fn(v : Double) -> String { "$" + arc_charts::fmt_grouped(v) }, format_tick=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }), arc::swarm_metric("seats", "Seats", log=true), arc::swarm_metric("months", "Tenure")]
      let cats = [arc::swarm_category("enterprise", "Enterprise"), arc::swarm_category("mid", "Mid-market"), arc::swarm_category("self", "Self-serve")]
      let _ = arc::Beeswarm(b, label=.Is("Customers by MRR"), data=.Is(%s), metrics=metrics, metric=.Is("mrr"), categories=.Is(cats), summarize=fn(items : Array[arc_charts::ArcSwarmItem], _b : Bool) -> String {
        let mut total = 0.0
        for it in items {
          for kv in it.values {
            if kv.0 == "mrr" {
              total = total + kv.1
            }
          }
        }
        "\\{items.length()} customers, $" + arc_charts::fmt_compact(total) + " MRR"
      })
    }'''%arr(its)
t=ref('sunburst')['tables'][0]
tree={}
for r in t[1:]:
    path=[p.strip() for p in r[0].split('/')]
    node=tree
    for p in path:
        node=node.setdefault(p,{})
    node['__v']=num(r[1])
def emit2(name,node,prefix):
    kids=[k for k in node if not k.startswith('__')]
    nid=(prefix+'/'+name).strip('/').lower()
    if not kids:
        return 'arc::tree_leaf(%s, %s, %s)'%(S(nid),S(name),D(node.get('__v',0)))
    return 'arc::tree_branch(%s, %s, %s)'%(S(nid),S(name),arr([emit2(k,node[k],nid) for k in kids]))
charts['sunburst']='''{
      let _ = arc::Sunburst(b, label=.Is("Cloud spend, September"), format_value=fn(v : Double) -> String { "$" + arc_charts::fmt_grouped(v / 1000.0, decimals=1, keep_zeros=true) + "K" }, data=.Is(arc::tree_branch("all", "All teams", %s)))
    }'''%arr([emit2(k,tree[k],'') for k in tree])
t=ref('sankey-flow')['tables'][0]
nodes=[]
for r in t[1:]:
    for n in (r[0],r[1]):
        if n not in nodes: nodes.append(n)
order_pref=['Organic','Paid','Referral','Activated','Not activated','Free','Pro','Team','Retained','Churned']
nodes=sorted(nodes,key=lambda n: order_pref.index(n) if n in order_pref else 99)
nid=lambda n: n.lower().replace(' ','-')
charts['sankey-flow']='''{
      let _ = arc::SankeyFlow(b, label=.Is("Signup journey"), unit="people", total_label="signups", columns=["Source", "Activation", "Plan", "90 days"], default_particles=false, nodes=.Is(%s), links=.Is(%s))
    }'''%(arr(['arc::sankey_node(%s, %s)'%(S(nid(n)),S(n)) for n in nodes]), arr(['arc::sankey_link(%s, %s, %s)'%(S(nid(r[0])),S(nid(r[1])),D(num(r[2]))) for r in t[1:]]))
t=ref('funnel-chart')['tables'][0]
charts['funnel-chart']='''{
      let _ = arc::FunnelChart(b, label=.Is("Checkout funnel"), unit="sessions", flow=.Is(false), segments=.Is([arc::funnel_segment("mobile", "Mobile"), arc::funnel_segment("desktop", "Desktop")]), stages=.Is(%s))
    }'''%arr(['arc::funnel_stage(%s, %s, values=[("mobile", %s), ("desktop", %s)])'%(S(nid(r[0])),S(r[0]),D(num(r[1])),D(num(r[2]))) for r in t[1:]])
t=ref('radar-chart')['tables'][0]
axes=['arc::radar_axis(%s, %s)'%(S(nid(r[0])),S(r[0])) for r in t[1:]]
ser=[]
for k,h in enumerate(t[0][1:]):
    ser.append('arc::radar_series(%s, %s, %s)'%(S(nid(h)),S(h),arr(['(%s, %s)'%(S(nid(r[0])),D(num(r[k+1]))) for r in t[1:]])))
charts['radar-chart']='''{
      let _ = arc::RadarChart(b, label=.Is("Office locations"), axes=.Is(%s), series=.Is(%s))
    }'''%(arr(axes),arr(ser))
t=ref('realtime-stream')['tables'][0]
vals=[num(r[1]) for r in t[1:]]
charts['realtime-stream']='''{
      let vals = %s
      let pts : Array[arc_charts::ArcStreamPoint] = []
      // sixty readings half a second apart: the table's last twenty after a quieter forty (with the spike the preview shows)
      for i in 0..<60 {
        let v = if i >= 40 { vals[i - 40] } else if i >= 16 && i <= 18 { 380.0 + (if i == 17 { 60.0 } else { 0.0 }) } else { vals[i %% 20] - 4.0 }
        pts.push(arc::stream_point(1.0e12 + i.to_double() * 500.0, v, anomaly=if i == 17 { "Spike" } else { "" }))
      }
      let _ = arc::RealtimeStream(b, label=.Is("p95 latency"), unit="ms", interval=500.0, points=.Is(pts))
    }'''%arr([D(v) for v in vals])
t=ref('race-bar-chart')['tables'][0]
grp={'Oak lounge chair':'furniture','Walnut sideboard':'furniture','Mushroom lamp':'lighting','Ceramic lamp':'lighting','Linen throw':'textiles','Wool rug':'textiles','Striped pillow':'textiles','Stoneware cups':'tableware','Stacked bowls':'tableware','Glass carafe':'tableware'}
items=['arc::race_item(%s, %s, group=%s)'%(S(nid(r[0])),S(r[0]),S(grp.get(r[0],''))) for r in t[1:]]
frames=[]
for k,per in enumerate(t[0][1:]):
    frames.append('arc::race_frame(%s, %s)'%(S(per),arr(['(%s, %s)'%(S(nid(r[0])),D(num(r[k+1]))) for r in t[1:]])))
charts['race-bar-chart']='''{
      let groups = [arc::race_group("furniture", "Furniture"), arc::race_group("lighting", "Lighting"), arc::race_group("textiles", "Textiles"), arc::race_group("tableware", "Tableware")]
      let _ = arc::RaceBarChart(b, label=.Is("Revenue by product"), auto_play=false, highlight="oak-lounge-chair", format_value=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }, format_tick=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }, items=.Is(%s), frames=.Is(%s), groups=.Is(groups))
    }'''%(arr(items),arr(frames))

out=['// Wave 4B pixel frames: each chart in a frame the size of its reference preview, its demo card, words and controls',
     '// placed where the reference lays them out (measured from the live page), the chart where the reference\'s figure',
     '// is, fed the reference demo\'s data (as its screen reader table publishes it). Generated; the data is the demo\'s.',
     '','import "arc"','import "arc_charts"','import "view"','']
out.append('fn w4b_px_scene(f : view::View, slug : String) -> Unit {')
out.append('  match slug {')
for s in order:
    L=lay[s]
    out.append(f'    {S(s)} => {{')
    out.extend(['  '+l for l in frame_code(s)])
    fig=L['figure']
    if fig is None:
        # the heatmap is its card's whole content: inside the card padding
        x,y,w,h=L['card']; fig=[x+21,y+21,w-42,h-42]
    if s=='gauge':
        out.append('      w4b_round_button(f, 278.0, 356.5, "−")')
        out.append('      w4b_round_button(f, 318.0, 356.5, "+")')
    x,y,w,h=fig
    out.append(f'      w4b_put(f, {D(x)}, {D(y)}, {D(w)}, fn(b : view::View) -> Unit ' + (charts[s] if charts[s].startswith('{') else '{\n      '+charts[s]+'\n    }') + ')')
    out.append('    }')
out.append('    _ => ()')
out.append('  }')
out.append('}')
open(os.path.join(ROOT,'packages','arc_shots','src','w4b_px.pion'),'w').write('\n'.join(out)+'\n')
print('ok', sum(len(c) for c in charts.values()))
