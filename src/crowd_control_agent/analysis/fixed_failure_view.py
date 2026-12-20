"""Self-contained comparison of matched actions. Source data are verified before rendering."""

import csv
import io
import json
from collections import Counter

from .fixed_failure import grouped


def geometry(rows):
    """Hindsight coverage using either a common arm or one choice per decision."""
    for key, part in grouped(rows, ("scene", "size", "axis", "level")):
        values = {}
        for column in ("known_pure", "pure_box"):
            single = Counter()
            adaptive = 0
            for _, group in grouped(part, ("history", "search")):
                q = {
                    r["arm"]: int(r[column])
                    if int(r[column]) >= int(r["minimum"])
                    else 0
                    for r in group
                }
                single.update(q)
                adaptive += max(q.values())
            values[column] = [max(single.values()), adaptive]
        yield dict(key, minimum=part[0]["minimum"], **values)


def render(z):
    data = {}
    for key in ("summary", "capacity", "arm_capacity", "arm_gates", "history"):
        rows = csv.DictReader(
            io.TextIOWrapper(z.open(key + ".csv"), encoding="utf-8-sig")
        )
        data[key] = [
            r
            for r in rows
            if r["sample"] == "rotation"
            or (
                r["budget"] == "32"
                and r.get("control") != "Fixed-reviewed"
                and (r["tax"] == "Tax-H" or r["scene"] == "both" or key == "history")
            )
        ]
    data["geometry"] = list(
        geometry(
            csv.DictReader(
                io.TextIOWrapper(z.open("sensor_capacity.csv"), encoding="utf-8-sig")
            )
        )
    )
    data["readings"] = list(
        csv.DictReader(
            io.TextIOWrapper(z.open("history_rules.csv"), encoding="utf-8-sig")
        )
    )
    return PAGE.replace(
        "__DATA__",
        json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        ),
    )


PAGE = r"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>固定措施何时失效 · 夫子庙与梨泰院</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1060px;padding:34px 4% 64px;color:#182f41;background:#fefefd;font:16px/1.7 system-ui,sans-serif;font-variant-numeric:tabular-nums}
h1{font:600 clamp(24px,4vw,36px)/1.4 serif;margin:0 0 8px}h2{margin:30px 0 10px;font-size:19px}p{margin:8px 0 14px}
header,small,.note{color:#475e6b;font-size:14px}header{letter-spacing:.07em;margin-bottom:10px}
form{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 12px;padding:12px 0;border-block:1px solid #9db1ba}
label{font-size:13px;flex:1;color:#425b68;min-width:135px}label:first-child{flex:1.5}label:nth-child(2){flex:1.4}
select{display:block;background:white;padding:6px 4px;font:15px system-ui;color:#123d52;border:1px solid #9db1ba;border-radius:0;width:100%;margin-top:5px}
select:disabled{color:#485d68;background:#f1f5f6;opacity:1}
.scroller{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}
th,td{text-align:right;border-bottom:1px solid #d1dde1;padding:6px 11px}th{font-weight:550;color:#415966;background:#f0f5f6}td:first-child,th:first-child{text-align:left}
#band{display:flex;height:19px;margin:14px 0 10px;background:#e5eaed}#key{display:flex;flex-wrap:wrap;gap:8px 24px;font-size:14px}
i{display:inline-block;width:10px;height:10px;margin-right:6px}b,strong{color:#005e5c}
details{margin-top:26px;border-top:1px solid #a8b8bf;padding-top:10px;font-size:14px}summary{cursor:pointer}
@media(max-width:600px){body{padding:24px 16px 40px;font-size:15px}label,label:first-child,label:nth-child(2){flex-basis:46%;min-width:120px}#key{gap:4px 12px}th,td{padding:5px 8px}}
</style>
<header>论文 B　 /　 管控决策配对复核　 /　 2026.12.20</header>
<h1>固定措施何时失效，换措施能解决多少？</h1>
<p class="note">每一行对照使用相同的待评客流。切换到轮换组，可查看不同预算和管理要求下单独更换措施的效果。</p>
<form>
<label>样本<select id="sample">
<option value="hist">两地逐段 · 46 段</option><option value="hard">夫子庙硬约束 · 24 段</option>
<option value="fzm96">夫子庙 · 96 状态</option><option value="fzm32">夫子庙 · 32 状态</option><option value="fzm12">夫子庙 · 12 状态</option>
<option value="itw96">梨泰院 · 96 状态</option><option value="itw32">梨泰院 · 32 状态</option><option value="itw12">梨泰院 · 12 状态</option>
</select></label>
<label>评价设置<select id="condition"></select></label><label>查询上限<select id="budget"></select></label>
<label>固定对照<select id="control"></select></label></form>
<main id="result" aria-live="polite"></main>
<details><summary>计数、预算和事后替换的含义</summary>
<p>有机会指五项主动措施中至少一项满足当前要求。成功指实际启用且合格。主动干预后仍违反硬约束、新增或加重越限，或现状已达标却增加规定代价，均计有害。未干预单独计数。综合代价按时间权重乘以人均行程时间，再加设施越限暴露和窗末惩罚。物理约束以秒/人为单位。</p>
<p>少量配对按查询上限除以 6 向下取整，充分配对按上限除以 2 向下取整，两者都不超过池大小。每对读取现状与一项固定措施。独立复核型保留两端复核。逐段比较先在标定历史选措。轮换组排除待评历史的所有轮换后选措。</p>
<p>同启用时机的替换只检查换措施的直接后果，使用已知评审结果。实际固定策略要自己判断何时启用。所有轮换按原历史嵌套，同一客流在不同目标、预算或次序下重复出现。</p>
</details>
<script>
const db=__DATA__;
const $=id=>document.getElementById(id), s=$('sample'), c=$('condition'), b=$('budget'), g=$('control');
const controls={'Fixed-sample':'少量配对','Fixed-pairs':'充分配对','Fixed-reviewed':'独立复核'};
const axes={weighted:'时间权重', time_cap:'追加行程上限',exposure_floor:'暴露削减下限'};
function setup(el,items,def){
 const old=el.value;el.replaceChildren(...items.map(([k,v])=>new Option(v,k)));
 el.value=items.some(t=>t[0]===old)?old:def;el.disabled=items.length<2;
}
function table(head,rows){return '<div class="scroller"><table><thead><tr>'+head.split('|').map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function paint(){
 const hist=['hist','hard'].includes(s.value), tax=s.value==='hard'?'Tax-H':'Tax-S';
 const scope=r=>hist?r.sample==='history'&&r.tax===tax:r.sample==='rotation'&&r.scene+r.size===s.value;
 let d=db.summary.filter(scope);
 const cond=r=>hist?r.track:r.axis+'/'+r.level;
 const conds=new Map(d.map(r=>[cond(r),hist?(r.track==='n15'?'扰动 0.15':'无扰动'):axes[r.axis]+' '+r.level+(r.axis==='weighted'?'':' 秒/人')]));
 setup(c,[...conds],hist?'n15':'weighted/1');
 d=d.filter(r=>cond(r)===c.value);
 setup(b,[...new Set(d.map(r=>r.budget))].sort((a,b)=>a-b).map(x=>[x,x+' 次']),'32');
 const filter=r=>scope(r)&&cond(r)===c.value&&r.budget===b.value;
 d=d.filter(filter);setup(g,d.map(r=>[r.control,controls[r.control]]),'Fixed-pairs');
 const r=d.find(r=>r.control===g.value), n=+r.opportunities;
 let msg=hist?(tax==='Tax-H'?'三桥在场人数按硬约束复评原决策。':'夫子庙 24 段，梨泰院 22 段。'):r.histories+' 段历史的 '+r.n+' 条轮换状态记录。';
 const fmt=x=>x>0?'+'+x:String(x);
 let page='<p>'+msg+' 共 <strong>'+n+'</strong> 次已知机会，确认无机会 '+r.no_option+' 次，机会未决 '+r.unknown+' 次。</p>';
 page+=table('策略|实际启用|成功 ↑|漏掉的机会 ↓|有害 ↓|有害性未决', [['A5o',r.a_act,r.a_hit,n-r.a_hit,r.a_harm,r.a_unknown_harm],[controls[g.value],r.f_act,r.f_hit,n-r.f_hit,r.f_harm,r.f_unknown_harm]]);
 const fields=[['共同成功',r.joint,'#345b79'],['仅 A5o 成功',r.a_only,'#13847b'],['仅固定策略成功',r.f_only,'#b27c3e'],['双方均未成功',r.missed_by_both,'#c7d0d5']];
 page+='<h2>机会逐一配对　·　A5o 成功净差 '+fmt(+r.net_hits)+'</h2>';
 if(n)page+='<div id="band">'+fields.map(([k,x,color])=>'<div title="'+k+' '+x+'" style="width:'+100*x/n+'%;background:'+color+'"></div>').join('')+'</div><div id="key">'+fields.map(([k,x,color])=>'<span><i style="background:'+color+'"></i>'+k+' '+x+'</span>').join('')+'</div>';
 page+='<p>'+(+r.switch_required?'有 '+r.switch_required+' 次机会需要换掉对照选定的措施，A5o 抓住 <b>'+r.necessary_hit+'</b> 次。':n?'已知机会中，未发现非换措施不可的情形。':'此组没有已确认的机会。')+(+r.gate_hit?'另有 <b>'+r.gate_hit+'</b> 次仅 A5o 成功，原固定措施本身合格。':'')+(+r.fixed_unknown?'固定措施合格性未决 '+r.fixed_unknown+' 次。':'')+'</p>';
 page+='<h2>有害干预　·　A5o 有害净差 '+fmt(+r.net_harm)+'</h2>';
 page+=table('双方都有害|靠不执行避免|改用合格措施避免|改用其他未合格措施避免|A5o 新增',[[r.harm_both,r.harm_avoided_hold,r.harm_avoided_hit,r.harm_avoided_other,r.harm_added]]);
 page+='<p class="note">净差均为 A5o 减固定对照。下列事后替换保留 A5o 的全部启用时机，未启用时继续维持现状。</p>';
 if(hist){
 const records=db.history.filter(x=>filter(x)&&x.control===r.control&&(x.allowed||+x.f_act||+x.a_act));
 const reason={hit:'已成功',outside:'读数在区间外',fewer_than_two:'合格样本不足',no_admissible_cut:'无可用阈值',bad_action:'有更合适措施',false_activation:'无机会仍启用',unavailable_arm:'固定措施失格'};
 const action=(x,y)=>x==='u0'?'维持现状':x+' · '+(y==='-'?'失格':y);
 page+='<h2>存在机会或实际启用的历史</h2>'+table('历史|合格措施|固定对照|固定策略结果|A5o|原措施放到 A5o 时机',records.map(x=>[x.history,x.allowed||'无',action(x.fixed,x.fixed_grade),reason[x.failure]||x.failure,action(x.dynamic,x.dynamic_grade),+x.a_act?action(x.arm,x.arm_grade):'维持现状']));
 page+='<p class="note">夫子庙固定 u1，梨泰院固定 u3。C1 为完全达标，C2 为合规缓解。横向滚动可查看全部列。</p>';
 const fields={square_blind_stock_people:'广场盲区人数（人）',crossing_people_min:'过桥来流（人/分）',north_blind_stock_people:'北侧盲区人数（人）',station_pulse_people:'车站单波客流（人/波）'};
 const checks=db.readings.filter(x=>x.track===c.value&&[g.value,'A5o'].includes(x.method)&&x.inside==='0'&&records.some(y=>y.history===x.history));
 const val=v=>Number(v).toFixed(2);
 if(checks.length)page+='<h2>哪些现场读数阻止了启用？</h2>'+table('历史|策略|条件措施|核验读数|允许区间|评审取值',checks.map(x=>[x.history,controls[x.method]||x.method,x.arm,fields[x.field]||x.field,val(x.lower)+' – '+val(x.upper),val(x.value)]));
 }else{
 const k=db.capacity.find(filter),arms=db.arm_capacity.filter(filter);
 page+='<h2>相同启用时机，换回一项固定措施</h2>';
 page+='<p>已知机会中，事后选一项措施最多覆盖 '+k.best_single+' 次。要覆盖全部已知机会，至少需要 '+k.min_arms+' 项措施。若只保留 A5o 已成功的 '+k.A5o_hits+' 次，最少需要 <b>'+k.A5o_hits_min_arms+'</b> 项。</p>';
 page+=table('逐项替换|全部机会中合格|保留原成功 ↑|替换后成功 ↑|替换后有害 ↓|有害性未决',arms.map(x=>[x.arm,x.eligible,x.retained_A5o_hits,x.eligible_on_A5o,x.harmful_on_A5o,x.harm_unknown_on_A5o]));
 const gates=db.arm_gates.filter(x=>filter(x)&&x.control===r.control);
 if(gates.length)page+='<h2>各固定措施自行拟合启用条件</h2><p class="note">每行用一项措施贯穿该组所有历史，按所选对照规则分别回放。此表用于检查选错固定措施的影响。</p>'+table('固定措施|实际启用|成功 ↑|有害 ↓|合格性未决|有害性未决',gates.map(x=>[x.arm,x.acted,x.hits,x.harm,x.unknown_grade,x.unknown_harm]));
 const x=db.geometry.find(t=>t.scene===r.scene&&t.size===r.size&&cond(t)===c.value);
 page+='<h2>完全知道评审结果时，现场条件能覆盖多少机会？</h2><p class="note">每个区间至少覆盖 '+x.minimum+' 个状态，区间内所有状态均须合格。每折可单独定阈值。此处仅检查规则表达能力，同一组不同预算共用。</p>'+table('规则|跨历史固定一项|每折单选一项|选措增加覆盖',[['单读数单侧阈值',...x.known_pure,x.known_pure[1]-x.known_pure[0]],['至多两项读数的单矩形',...x.pure_box,x.pure_box[1]-x.pure_box[0]]]);
 }
 $('result').innerHTML=page;
}
for(const el of [s,c,b,g])el.onchange=paint;paint();
</script></html>"""
