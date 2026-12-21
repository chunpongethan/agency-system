"""Build public MP4 视频课 pages (/training/<slug>/index.html) for the three 皇牌课程.
Each page: chapter list, 16:9 player, per-episode 5-question quiz (from the in-app 課程考核 seeds),
tracker.js hooks (open / finish only when >=80% actually played / quiz score)."""
import json, os, shutil

Q = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'mp4_course_quiz.json'), encoding='utf-8'))
B = 'https://app.heritree.hk/training/'
COURSES = {
  'par101': dict(slug='hk-par-101-video', unit='章', title='香港分红险 <em>101</em>', ptitle='香港分红险 101 · 视频课',
    desc='从产品结构到提取设计，一套读懂储蓄分红险。4 章视频，约 28 分钟；每章看完有 5 道课后小测。',
    eps=[('产品与运作', 467.6), ('回报与实现率', 427.3), ('独有功能', 300.7), ('复利与提取', 460.2)],
    links=[('分红险问答特训', B + 'hk-participating-insurance-qa.html'), ('详细学习笔记', B + 'par-notes.html'), ('分红险 H5 视频课', B + 'hk-participating-insurance-video/')]),
  'pf': dict(slug='premium-financing-video', unit='集', title='保费<em>融资</em>', ptitle='保费融资 · 视频课',
    desc='用银行的钱，放大分红保单的回报。3 集视频，约 12 分钟；每集看完有 5 道课后小测。',
    eps=[('概念与条款', 263.8), ('首日价值与案例', 186.9), ('压力测试、流程与风险', 287.0)],
    links=[('分红险问答特训', B + 'hk-participating-insurance-qa.html'), ('香港分红险 101', B + 'hk-par-101-video/')]),
  'pa': dict(slug='property-activation-video', unit='集', title='私行房产<em>收益方案</em>', ptitle='私行房产收益方案 · 视频课',
    desc='活化闲置房产，配置收息资产，产生每年现金流。6 集视频，约 30 分钟；每集看完有 5 道课后小测。',
    eps=[('Why · 客户故事', 226.2), ('How · 三步方案', 296.9), ('What · 债券基础', 390.0), ('选发行人与价格', 330.0), ('融资工具', 287.1), ('实证与风险', 267.5)],
    links=[('私行房产问答特训', B + 'private-bank-property-qa.html'), ('详细学习笔记', B + 'property-notes.html'), ('私行房产 H5 视频课', B + 'private-bank-property-video/')]),
}

TPL = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>__PTITLE__</title>
<style>
:root{--bg:#F8EEDD;--paper:#FFFBF3;--ink:#3B220F;--muted:#7A5A3C;--line:#EAD7B5;--brown:#5A2E12;--gold:#C9862E;--gold-deep:#A86A1C;--green:#2F6B2A;--red:#A52A1F;
--display:"Noto Serif SC","Songti SC","STSong",serif;--body:"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",system-ui,sans-serif}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);-webkit-font-smoothing:antialiased}
.wrap{max-width:760px;margin:0 auto;padding:20px 16px 40px}
header{display:flex;flex-direction:column;gap:8px;padding:8px 4px 4px}
header img{width:72px}
.eyb{font-size:13px;letter-spacing:.3em;color:var(--gold-deep);font-weight:700}
h1{margin:0;font-family:var(--display);font-size:clamp(28px,7vw,40px);line-height:1.2;color:var(--brown)}
h1 em{font-style:normal;color:var(--gold-deep)}
.desc{margin:0;color:var(--muted);font-size:14.5px;line-height:1.7}
.list{display:flex;flex-direction:column;gap:10px;margin:18px 0}
.ep{display:flex;align-items:center;gap:12px;background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:12px 14px;cursor:pointer;text-align:left;font:inherit;color:inherit;width:100%}
.ep:hover{border-color:var(--gold)}
.ep.cur{border-color:var(--gold);box-shadow:0 0 0 2px rgba(201,134,46,.25)}
.ep .n{flex:none;width:34px;height:34px;border-radius:50%;background:var(--brown);color:#FCE9C8;display:flex;align-items:center;justify-content:center;font-weight:800}
.ep.done .n{background:var(--green)}
.ep .t{flex:1;font-weight:700;font-size:15.5px;line-height:1.4}
.ep .d{flex:none;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.ep .s{display:block;font-weight:500;font-size:12px;color:var(--green);margin-top:2px}
.btn{display:block;width:100%;border:0;border-radius:12px;padding:14px 16px;font:inherit;font-weight:800;font-size:16px;cursor:pointer;background:var(--brown);color:#FCE9C8;text-align:center;text-decoration:none}
.btn.ghost{background:var(--paper);color:var(--brown);border:1px solid var(--line)}
.row{display:flex;gap:10px;flex-wrap:wrap}.row>*{flex:1 1 140px}
.links{display:flex;flex-direction:column;gap:10px;margin-top:14px}
.htqa-who{margin:12px 2px 0;font-size:13px;color:var(--muted)}.htqa-who button{margin-left:8px;border:0;background:none;color:var(--gold-deep);text-decoration:underline;font:inherit;cursor:pointer}
.foot{margin-top:22px;font-size:12px;line-height:1.7;color:var(--muted)}
#player{display:none}
.top{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.top button{border:1px solid var(--line);background:var(--paper);border-radius:999px;padding:6px 12px;font:inherit;font-size:14px;color:var(--brown);cursor:pointer}
.top .ct{flex:1;font-weight:800;color:var(--brown);font-size:15.5px;line-height:1.35}
.vbox{position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:12px;overflow:hidden;box-shadow:0 8px 24px rgba(90,46,18,.2)}
video{width:100%;height:100%;display:block;background:#000}
.hint{font-size:12.5px;color:var(--muted);margin:8px 2px 0}
.spd{display:flex;align-items:center;gap:6px;margin:10px 2px 0;font-size:13px;color:var(--muted)}.spd button{border:1px solid var(--line);background:var(--paper);border-radius:999px;padding:5px 12px;font:inherit;font-size:13px;color:var(--brown);cursor:pointer}.spd button.on{background:var(--brown);color:#FCE9C8;border-color:var(--brown)}
#quiz{display:none;margin-top:16px;background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:16px}
#quiz h2{margin:0 0 4px;font-family:var(--display);font-size:20px;color:var(--brown)}
#qnote{margin:0 0 10px;font-size:13px;color:var(--muted)}#qnote.warn{color:var(--red);font-weight:700}
.q{margin:14px 0 6px;font-weight:700;line-height:1.6}
.o{display:block;width:100%;text-align:left;margin:6px 0;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;font:inherit;font-size:14.5px;line-height:1.5;color:inherit;cursor:pointer}
.o.ok{border-color:var(--green);background:#EEF5E8}.o.bad{border-color:var(--red);background:#FBECE8}.o:disabled{cursor:default}
.x{font-size:13.5px;line-height:1.65;color:var(--muted);padding:4px 2px 0}.x b{color:var(--ink)}
#score{display:none;margin:16px 0 12px;font-weight:800;color:var(--brown);font-size:16px}
</style>
<script>window.MODULES=__MODULES__;</script>
<script src="../tracker.js"></script>
</head><body>
<div class="wrap">
 <section id="home">
  <header><img src="logo.png" alt="Heritree 承瑞"><div class="eyb">承瑞商学院 · 视频课</div><h1>__TITLE__</h1><p class="desc">__DESC__</p></header>
  <div class="list" id="list"></div>
  <button class="btn" id="bstart" type="button">开始观看</button>
  <div id="htqa-anchor"></div>
  <div class="links">__LINKS__</div>
  <p class="foot">*仅供承瑞内部顾问培训使用，请勿转发客户。视频中的案例数字为示意，利率、价值及条款以保险公司、银行的正式文件为准。</p>
 </section>
 <section id="player">
  <div class="top"><button id="bback" type="button">‹ 目录</button><div class="ct" id="ct"></div></div>
  <div class="vbox"><video id="v" controls playsinline preload="metadata"></video></div>
  <div class="spd" id="spd">播放速度 <button type="button" data-r="1">1x</button><button type="button" data-r="1.25">1.25x</button><button type="button" data-r="1.5">1.5x</button></div>
  <p class="hint">看满本__UNIT__约 80% 才算完成。看完会出现课后小测。</p>
  <div id="quiz"><h2>课后小测</h2><p id="qnote"></p><div id="qlist"></div><div id="score"></div>
   <div class="row"><button class="btn ghost" id="qmenu" type="button">回到目录</button><button class="btn" id="qnext" type="button">下一__UNIT__ ›</button></div></div>
 </section>
</div>
<script>
(function(){
var EP=__EPS__, QZ=__QUIZ__, UNIT="__UNIT__", KEY="ht-__SLUG__";
function $(i){return document.getElementById(i);}
function mod(i){return window.MODULES[i];}
function fmt(s){s=Math.round(s);return Math.floor(s/60)+":"+("0"+s%60).slice(-2);}
var prog={done:{},w:{},t:{},cur:0,rate:1.25};
try{var s=JSON.parse(localStorage.getItem(KEY)||"null"); if(s) prog=Object.assign(prog,s);}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(prog));}catch(e){}}
var v=$("v"), cur=-1;
function rate(r){ prog.rate=r; v.defaultPlaybackRate=r; v.playbackRate=r;
  [].forEach.call($("spd").querySelectorAll("button"),function(b){ b.className= (+b.getAttribute("data-r")===r)?"on":""; }); save(); }
[].forEach.call(document.querySelectorAll("#spd button"),function(b){ b.addEventListener("click",function(){ rate(+b.getAttribute("data-r")); }); });
v.addEventListener("loadedmetadata",function(){ v.playbackRate=prog.rate||1.25; });
v.addEventListener("play",function(){ if(v.playbackRate!==(prog.rate||1.25)) v.playbackRate=prog.rate||1.25; });
function list(){
  var L=$("list"); L.innerHTML="";
  EP.forEach(function(e,i){
    var b=document.createElement("button"); b.type="button";
    b.className="ep"+(prog.done[i+1]?" done":"")+(i===prog.cur?" cur":"");
    b.innerHTML='<span class="n">'+(prog.done[i+1]?"✓":(i+1))+'</span><span class="t">第'+(i+1)+UNIT+' · '+e.t+(prog.done[i+1]?'<span class="s">已完成</span>':'')+'</span><span class="d">'+fmt(e.d)+'</span>';
    b.addEventListener("click",function(){open(i);});
    L.appendChild(b);
  });
  var any=Object.keys(prog.done).length;
  $("bstart").textContent= any? (any>=EP.length?"重新观看":"继续观看 · 第"+(prog.cur+1)+UNIT) : "开始观看";
}
function show(id){$("home").style.display=id==="home"?"block":"none";$("player").style.display=id==="player"?"block":"none";window.scrollTo(0,0);}
var lastT=null;
function open(i){
  cur=i; prog.cur=i; save();
  $("ct").textContent="第"+(i+1)+UNIT+" · "+EP[i].t;
  $("quiz").style.display="none"; $("score").style.display="none";
  v.src="ep"+(i+1)+".mp4"; lastT=null;
  var t=prog.t[i+1]||0; if(t>5 && t<EP[i].d-10){ v.addEventListener("loadedmetadata",function f(){v.removeEventListener("loadedmetadata",f);try{v.currentTime=t;}catch(e){}}); }
  show("player");
  if(window.HTQA) HTQA.open(mod(i));
  var p=v.play(); if(p&&p.catch) p.catch(function(){});
}
v.addEventListener("timeupdate",function(){
  if(cur<0) return; var t=v.currentTime;
  if(!v.paused && !v.seeking && lastT!==null){ var d=t-lastT; if(d>0 && d<1.5){ prog.w[cur+1]=(prog.w[cur+1]||0)+d; } }
  lastT=t; prog.t[cur+1]=t;
});
v.addEventListener("seeking",function(){lastT=null;});
v.addEventListener("pause",save);
v.addEventListener("ended",function(){
  var n=cur+1, full=(prog.w[n]||0)>=0.8*(v.duration||EP[cur].d);
  if(full){ prog.done[n]=true; if(window.HTQA) HTQA.log("finish",mod(cur)); }
  prog.w[n]=0; prog.t[n]=0; save(); quiz(full);
});
function quiz(full){
  var n=cur+1, qs=QZ[n]||[], ql=$("qlist"), right=0, ans=0;
  $("qnote").textContent= full ? "共 "+qs.length+" 题，选一个答案即可看到解析。" : "未完整观看，本"+UNIT+"暂不计完成。仍可做小测。";
  $("qnote").className= full ? "" : "warn";
  ql.innerHTML=""; $("score").style.display="none";
  qs.forEach(function(it,qi){
    var box=document.createElement("div");
    var q=document.createElement("div"); q.className="q"; q.textContent=(qi+1)+". "+it.q; box.appendChild(q);
    var bs=[];
    it.o.forEach(function(o,oi){
      var b=document.createElement("button"); b.type="button"; b.className="o"; b.textContent="ABCD"[oi]+". "+o;
      b.addEventListener("click",function(){
        bs.forEach(function(x,xi){x.disabled=true; if(xi===it.a) x.classList.add("ok");});
        if(oi!==it.a) b.classList.add("bad"); else right++;
        ans++;
        var x=document.createElement("div"); x.className="x"; x.innerHTML="<b>"+(oi===it.a?"答对了。":"正确答案："+"ABCD"[it.a]+"。")+"</b>"; x.appendChild(document.createTextNode(it.x)); box.appendChild(x);
        if(ans===qs.length){ $("score").textContent="本"+UNIT+"小测："+right+" / "+qs.length+(right/qs.length>=0.8?" · 达标":" · 未达 80%，建议重看"); $("score").style.display="block"; if(window.HTQA) HTQA.log("quiz",mod(cur),right,qs.length); }
      });
      bs.push(b); box.appendChild(b);
    });
    ql.appendChild(box);
  });
  $("qnext").style.display= cur<EP.length-1 ? "block" : "none";
  $("quiz").style.display="block";
  $("quiz").scrollIntoView({behavior:"smooth",block:"start"});
}
$("bstart").addEventListener("click",function(){open(prog.cur||0);});
$("bback").addEventListener("click",function(){v.pause();save();list();show("home");});
$("qmenu").addEventListener("click",function(){list();show("home");});
$("qnext").addEventListener("click",function(){open(cur+1);});
window.addEventListener("pagehide",function(){save();});
rate(prog.rate||1.25);
list();
})();
</script>
</body></html>
'''

OUT = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'public', 'training')
for key, c in COURSES.items():
    q = Q[key]
    eps = [{'t': t, 'd': d} for t, d in c['eps']]
    mods = [{'id': 'ch%d' % (i + 1), 'name': '第%d%s · %s' % (i + 1, c['unit'], t)} for i, (t, _) in enumerate(c['eps'])]
    links = ''.join('<a class="btn ghost" href="%s">%s</a>' % (u, l) for l, u in c['links'])
    html = (TPL.replace('__PTITLE__', c['ptitle']).replace('__TITLE__', c['title']).replace('__DESC__', c['desc'])
            .replace('__LINKS__', links).replace('__UNIT__', c['unit']).replace('__SLUG__', c['slug'])
            .replace('__MODULES__', json.dumps(mods, ensure_ascii=False)).replace('__EPS__', json.dumps(eps, ensure_ascii=False))
            .replace('__QUIZ__', json.dumps(q['quiz'], ensure_ascii=False)))
    d = os.path.join(OUT, c['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html)
    if os.path.exists('/home/claude/salesvid/logo.png'): shutil.copy('/home/claude/salesvid/logo.png', d)
    for i in range(len(eps)):
        src = '/home/claude/mp4c/%s/ep%d.mp4' % (key, i + 1)
        if os.path.exists(src): shutil.copy(src, d)
    print(c['slug'], len(eps), 'eps', sum(len(v) for v in q['quiz'].values()), 'qs')
