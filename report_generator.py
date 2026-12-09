"""Standalone interactive benchmark report; no web server required."""
import json
from pathlib import Path
from plotly.offline import get_plotlyjs
from models import ReportData
from serializer import to_serializable


def generate_html_report(data: ReportData, output_path: Path) -> None:
    payload = json.dumps(to_serializable(data), allow_nan=False).replace('<', '\\u003c')
    html = TEMPLATE.replace('/* PLOTLY */', get_plotlyjs()).replace('/* DATA */', payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding='utf-8')


TEMPLATE = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Performance Analysis Report</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0c111b;color:#e4eaf4;font:14px system-ui,sans-serif}main{max-width:1440px;margin:auto;padding:32px}h1{font-size:32px;margin:8px 0}h2{font-size:21px;margin:0 0 16px}h3{font-size:15px;color:#aab9cd}p,small{color:#9baac0}section{background:#141d2b;border:1px solid #29364a;border-radius:12px;padding:22px;margin:22px 0}.eyebrow{color:#79c7f5;letter-spacing:2px;font-size:12px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.card{background:#1b2738;padding:16px;border-radius:8px}.card strong{display:block;font-size:24px;margin-top:8px}.controls{display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin:12px 0}select,input{background:#202d40;color:#e4eaf4;border:1px solid #40516a;border-radius:5px;padding:7px}label{color:#bac8db}table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:10px;text-align:left;border-bottom:1px solid #29364a;white-space:nowrap}th{color:#aab9cd;cursor:pointer;background:#1b2738;position:sticky;top:0} .scroll{overflow:auto;max-height:480px}.improved{color:#55d6a0}.regressed{color:#ff8290}.unchanged{color:#aab9cd}.plot{min-height:330px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}nav a{color:#79c7f5;margin-right:18px} @media(max-width:600px){main{padding:12px}section{padding:12px}}
.stat-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.stat-plot{height:260px;min-width:0;border:1px solid #29364a;border-radius:8px;overflow:hidden}@media(max-width:1100px){.stat-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:650px){.stat-grid{grid-template-columns:minmax(0,1fr)}}
</style><script>/* PLOTLY */</script></head><body><main><div class="eyebrow">AUTOMATED PERFORMANCE BENCHMARK</div><h1>Performance Analysis Report</h1><p id="session"></p><nav><a href="#overview">Overview</a><a href="#summary">Scenario summary</a><a href="#continuous">Continuous</a><a href="#spatial">Spatial</a><a href="#critical">Segments</a></nav>
<section id="overview"><h2>01 / Session overview</h2><div id="cards" class="cards"></div></section>
<section id="summary"><h2>02 / Scenario performance</h2><div id="summaryTable" class="scroll"></div><div class="controls"><label>Metric <select id="sm"></select></label></div><div id="summaryPlot" class="stat-grid"></div><p>Scenario percentiles are averages of run percentiles.</p><p>Change (%) is relative to baseline; negative values indicate lower metric cost.</p><h3>Dominant metric distribution</h3><div class="stat-grid"><div id="dominant" class="stat-plot"></div></div><p>Dominant metric distribution is a heuristic among over-budget frames, not a causal bottleneck diagnosis.</p></section>
<section id="continuous"><h2>03 / Continuous performance</h2><div class="controls"><label>Metric <select id="cm"></select></label><label>Repeat <select id="repeat"></select></label><label><input type="checkbox" id="budget" checked> Frame budget reference</label><label><input type="checkbox" id="spikes" checked> FrameTime spikes</label></div><div id="scenarioChecks" class="controls"></div><div id="continuousPlot" class="plot"></div><p id="continuousStatus" aria-live="polite"></p><p>Individual runs aligned by spline distance. Spike thresholds are relative to each run.</p></section>
<section id="spatial"><h2>04 / Spatial performance & regression</h2><div class="controls"><label>Metric <select id="pm"></select></label><label>Statistic <select id="ps"></select></label><label>Candidate <select id="candidate"></select></label></div><div id="absolute" class="plot"></div><div id="delta" class="plot"></div><div id="heat" class="plot"></div><p>Segment positions represent nominal bin starts in Unreal units (cm). Missing comparisons are blank, not unchanged.</p></section>
<section id="critical"><h2>05 / Segment inspection</h2><div class="controls"><label>Status <select id="status"><option value="all">All</option><option>regressed</option><option>improved</option><option>unchanged</option><option>undefined</option></select></label><span id="rowCount"></span></div><div id="segments" class="scroll"></div><p>Uses spatial metric, statistic and candidate selections above. Click a column heading to sort. Coverage is the number of contributing runs and valid frame samples.</p></section></main>
<script>
const D=/* DATA */;const A=D.analysis,C=A.config,S=A.scenario_analysis,SP=A.scenario_spatial_analysis,R=D.segment_comparison_data;const $=id=>document.getElementById(id);const names=S.map(s=>s.scenario_name), candidates=A.spatial_comparisons.map(s=>s.candidate_name);const palette=['#65b9fa','#f4b66c','#a997ff','#55d6a0','#f17ca7'];const color=n=>palette[Math.max(0,names.indexOf(n))%palette.length];const fmt=(v,d=3)=>v==null?'—':typeof v==='number'?v.toFixed(d):String(v);const pct=v=>v==null?'—':fmt(v,2)+'%';
function node(tag,text){const e=document.createElement(tag);e.textContent=text;return e}function options(id,values){$(id).replaceChildren(...values.map(v=>{let o=node('option',v);o.value=v;return o}))}function card(k,v){let e=node('div','');e.className='card';e.append(node('small',k),node('strong',v));$('cards').append(e)}
function table(id,headers,rows){let host=$(id),t=node('table',''),head=t.createTHead(),hr=head.insertRow(),body=t.createTBody();let direction=1;function render(){body.replaceChildren();for(const row of rows){let tr=body.insertRow();for(const v of row){let td=tr.insertCell();td.textContent=typeof v==='number'?fmt(v):v??'—';if(['improved','regressed','unchanged'].includes(v))td.className=v}}}headers.forEach((h,i)=>{let th=node('th',h);hr.append(th);th.onclick=()=>{rows.sort((a,b)=>{let x=a[i],y=b[i];if(x==null)return 1;if(y==null)return -1;return direction*(typeof x==='number'&&typeof y==='number'?x-y:String(x).localeCompare(String(y)))});direction*=-1;render()}});render();host.replaceChildren(t)}
function plot(id,traces,title,y,x='Spline distance (cm)',shapes=[],range=null){Plotly.react(id,traces,{title:{text:title,font:{size:16}},paper_bgcolor:'#141d2b',plot_bgcolor:'#101824',font:{color:'#cbd7e7'},margin:{l:65,r:24,t:52,b:60},xaxis:{title:x,gridcolor:'#29364a'},yaxis:{title:y,gridcolor:'#29364a',...(range?{range,autorange:false}:{autorange:true})},legend:{orientation:'h',y:-0.25},shapes,autosize:true},{responsive:true,displaylogo:false})}function line(y){return {type:'line',xref:'paper',x0:0,x1:1,y0:y,y1:y,line:{color:'#f4b66c',dash:'dash',width:1}}}
$('session').textContent=D.session_id+'  |  Baseline: '+C.baseline_name;for(const [k,v] of Object.entries({'Scenarios':S.length,'Total runs':A.run_analysis.length,'Frame budget (ms)':fmt(C.frame_budget_ms,2),'Segment size (cm)':C.segment_size,'Regression threshold':pct(C.threshold_pct),'Spike multiplier':C.spike_multiplier}))card(k,v);
for(const id of ['sm','cm','pm']){options(id,C.metrics);if(C.metrics.includes('GPUTime'))$(id).value='GPUTime';}options('ps',C.stat_keys);options('candidate',candidates);options('repeat',['All',...new Set(Object.values(D.continuous_data).flatMap(Object.keys))]);
for(const n of names){let l=node('label',''),c=document.createElement('input');c.type='checkbox';c.checked=true;c.value=n;c.onchange=continuous;l.append(c,document.createTextNode(' '+n));$('scenarioChecks').append(l)}
table('summaryTable',['Scenario','Runs','Mean frame (ms)','P95 frame (ms)','Over budget (%)','Run mean CV (%)'],S.map(s=>[s.scenario_name,s.run_count,s.agg_metric_stats.FrameTime?.mean,s.agg_metric_stats.FrameTime?.p95,s.agg_frame_budget_stats.total_over_budget_pct,s.run_count>1?s.agg_variability_stats.FrameTime?.cv_pct:null]));
function summary(){
    const m=$('sm').value, host=$('summaryPlot');
    for(const child of host.children) Plotly.purge(child);
    host.replaceChildren();
    for(const k of C.stat_keys){
        const chart=node('div',''); chart.className='stat-plot'; host.append(chart);
        const values=S.map(s=>s.agg_metric_stats[m]?.[k]??null);
        const comparisons=new Map(A.scenario_comparisons.map(c=>[c.candidate_name,(c.metric_comparisions??c.metric_comparisons)?.[m]?.[k]]));
        const changes=names.map(n=>{
            if(n===C.baseline_name) return '';
            const v=comparisons.get(n)?.delta_pct;
            return Number.isFinite(v)?(v>0?'+':'')+fmt(v,2)+'%':'N/A';
        });
        const max=Math.max(0,...values.filter(v=>Number.isFinite(v)));
        Plotly.newPlot(chart,[{type:'bar',x:names,y:values,width:0.30,
            marker:{color:names.map(color)},text:values.map((v,i)=>v==null?'':fmt(v,2)+(changes[i]?'<br>'+changes[i]:'')),customdata:changes.map(v=>v?'Change: '+v:''),
            textposition:'outside',cliponaxis:false,hovertemplate:'%{x}<br>%{y:.3f} ms<br>%{customdata}<extra></extra>'}],
            {title:{text:m+' / '+k,font:{size:15}},paper_bgcolor:'#141d2b',plot_bgcolor:'#101824',
            font:{color:'#cbd7e7',size:11},margin:{l:52,r:16,t:44,b:54},
            xaxis:{type:'category',automargin:true},yaxis:{title:'ms',gridcolor:'#29364a',range:[0,max>0?max*1.42:1]},
            showlegend:false,autosize:true},{responsive:true,displaylogo:false});
    }
}
Plotly.newPlot('dominant',C.bottleneck_metrics.map((m,i)=>({type:'bar',name:m,x:names,y:S.map(s=>s.agg_bottleneck_stats[m]?.percentage??0),width:0.30,marker:{color:palette[i%palette.length]},hovertemplate:'%{x}<br>%{y:.2f}%<extra>'+m+'</extra>'})),{barmode:'stack',paper_bgcolor:'#141d2b',plot_bgcolor:'#101824',font:{color:'#cbd7e7',size:11},xaxis:{type:'category',automargin:true},yaxis:{title:'Over-budget (%)',range:[0,100],gridcolor:'#29364a'},legend:{orientation:'h',x:0,y:-0.25,font:{size:10}},margin:{l:58,r:16,t:20,b:82},autosize:true},{responsive:true,displaylogo:false});
function continuous(){
    const m=$('cm').value,r=$('repeat').value,tr=[];
    const budgetSupported=m==='FrameTime'||m==='GPUTime';
    $('budget').disabled=!budgetSupported;
    const showBudget=budgetSupported&&$('budget').checked&&Number.isFinite(C.frame_budget_ms);
    let lo=Infinity,hi=-Infinity,spikeCount=0,unmapped=0;
    function include(v){if(Number.isFinite(v)){lo=Math.min(lo,v);hi=Math.max(hi,v)}}
    for(const c of $('scenarioChecks').querySelectorAll('input:checked')){
        const n=c.value;
        for(const [rep,v] of Object.entries(D.continuous_data[n]??{})){
            if(r!=='All'&&r!==rep)continue;
            const name=n+' / R'+rep, ys=v.metrics[m]??[];
            ys.forEach(include);
            tr.push({type:'scattergl',mode:'lines',name,x:v.distance,y:ys,line:{color:color(n),width:1.5},connectgaps:false});
            const sp=D.spike_data[n]?.[rep];
            if(!$('spikes').checked||!sp)continue;
            const sx=[],sy=[];
            // Match recorded spike distances to raw samples; ambiguous matches are omitted.
            const positions=new Map();
            if(m!=='FrameTime')v.distance.forEach((d,i)=>positions.set(d,positions.has(d)?-1:i));
            (sp.distance??[]).forEach((d,i)=>{
                const j=positions.get(d);
                const y=m==='FrameTime'?sp.frame_time[i]:j>=0?ys[j]:null;
                if(Number.isFinite(d)&&Number.isFinite(y)){sx.push(d);sy.push(y);include(y)}else unmapped++;
            });
            spikeCount+=sx.length;
            if(sx.length)tr.push({type:'scattergl',mode:'markers',name:name+' FrameTime spikes',x:sx,y:sy,marker:{color:color(n),symbol:'x',size:10,line:{width:1}},hovertemplate:'%{x} cm<br>'+m+': %{y:.3f} ms<br>FrameTime spike<extra>%{fullData.name}</extra>'});
        }
    }
    if(showBudget)include(C.frame_budget_ms);
    const pad=Number.isFinite(lo)?Math.max((hi-lo)*0.08,0.15):0;
    const range=Number.isFinite(lo)?[Math.max(0,lo-pad),hi+pad]:null;
    const shapes=showBudget?[line(C.frame_budget_ms)]:[];
    plot('continuousPlot',tr,m+' by distance','Time (ms)',undefined,shapes,range);
    const notes=[];
    if(showBudget)notes.push('Frame budget reference: '+fmt(C.frame_budget_ms,2)+' ms'+(m==='GPUTime'?' (whole-frame target, not GPU-only budget)':''));
    if(!budgetSupported)notes.push('Frame budget reference is available for FrameTime and GPUTime.');
    if($('spikes').checked)notes.push(spikeCount?spikeCount+' FrameTime spike markers shown on '+m+'.':'No FrameTime spike markers available for this selection.');
    if(unmapped)notes.push(unmapped+' spike samples could not be uniquely matched.');
    $('continuousStatus').textContent=notes.join(' | ');
}
function spatial(){let m=$('pm').value,k=$('ps').value,n=$('candidate').value;let ids=[...new Set(SP.flatMap(s=>Object.keys(s.segments).map(Number)))].sort((a,b)=>a-b),x=ids.map(i=>i*C.segment_size);let rows=R.filter(v=>v.metric===m&&v.statistic===k);let chosen=rows.filter(v=>v.candidate_name===n);let lookup=new Map(chosen.map(v=>[v.segment_id,v]));plot('absolute',SP.filter(s=>s.scenario_name===C.baseline_name||s.scenario_name===n).map(s=>({type:'scatter',mode:'lines+markers',name:s.scenario_name,x,y:ids.map(i=>s.segments[i]?.agg_metric_stats[m]?.[k]??null),line:{color:color(s.scenario_name)},connectgaps:false})),m+' / '+k+' — absolute','Time (ms)',undefined,m==='FrameTime'?[line(C.frame_budget_ms)]:[]);plot('delta',[{type:'scatter',mode:'lines+markers',name:n,x,y:ids.map(i=>lookup.get(i)?.delta_pct??null),connectgaps:false,line:{color:color(n)}}],'Change vs baseline','Change (%)',undefined,[line(0),line(C.threshold_pct),line(-C.threshold_pct)]);let maps=candidates.map(n=>new Map(rows.filter(v=>v.candidate_name===n).map(v=>[v.segment_id,v])));let codes={improved:-1,unchanged:0,regressed:1};plot('heat',[{type:'heatmap',x,y:candidates,z:maps.map(map=>ids.map(i=>codes[map.get(i)?.classification]??null)),customdata:maps.map(map=>ids.map(i=>{let v=map.get(i);return v?v.classification+' / '+pct(v.delta_pct):'Missing or undefined'})),hovertemplate:'%{y}<br>%{x} cm<br>%{customdata}<extra></extra>',zmin:-1,zmax:1,colorscale:[[0,'#239b70'],[0.333,'#239b70'],[0.334,'#596579'],[0.666,'#596579'],[0.667,'#cf5265'],[1,'#cf5265']],colorbar:{tickvals:[-1,0,1],ticktext:['Improved','Unchanged','Regressed']},hoverongaps:false}],'Regression classification','Candidate');segments()}
function segments(){let rows=R.filter(v=>v.metric===$('pm').value&&v.statistic===$('ps').value&&v.candidate_name===$('candidate').value&&($('status').value==='all'||v.classification===$('status').value));rows.sort((a,b)=>(b.delta_pct??-Infinity)-(a.delta_pct??-Infinity));$('rowCount').textContent=rows.length+' segments';table('segments',['ID','Start (cm)','End (cm)','Baseline (ms)','Candidate (ms)','Change (%)','Status','Baseline runs','Candidate runs','Baseline samples','Candidate samples'],rows.map(v=>[v.segment_id,v.start_distance,v.end_distance,v.baseline,v.candidate,v.delta_pct,v.classification,v.baseline_run_count,v.candidate_run_count,v.baseline_sample_count,v.candidate_sample_count]))}
$('sm').onchange=summary;for(const id of ['cm','repeat','budget','spikes'])$(id).onchange=continuous;for(const id of ['pm','ps','candidate'])$(id).onchange=spatial;$('status').onchange=segments;summary();continuous();spatial();
</script></body></html>'''
