(function(){
"use strict";
var SITE=window.SITE||{},PAGE=document.body.dataset.page,APP=document.getElementById("app");
var CL=[6,7,8,9,10,11,12],YRS=["2026-27","2025-26","2024-25","2023-24"];
var DIST=["Jammu","Samba","Kathua","Udhampur","Reasi","Ramban","Doda","Kishtwar","Rajouri","Poonch"];
var T={syllabus:["Syllabus","syllabus.html","icon-syllabus","Official course content, by class and subject.","syllabus course content"],papers:["Previous Papers","papers.html","icon-question-papers","Question papers from the last three years.","previous papers question paper"],results:["Results","results.html","icon-results","Result notices and gazettes.","result"],dates:["Date Sheets","date-sheets.html","icon-date-sheets","Examination schedules.","date sheet exam schedule"],notices:["Notifications","notifications.html","icon-notifications","Circulars and official announcements.","notification notice circular"],scholarships:["Scholarships","scholarships.html","icon-scholarships","Schemes and application notices.","scholarship scheme"]};
var ST={VERIFIED_OFFICIAL:["ok","Verified official","Official source, fingerprint recorded, no conflicts."],OFFICIAL_NOT_FULLY_VERIFIED:["of","Official source · checked 5 Dec 2026","The link points to the official website and was opened and checked on 5 December 2026."],SUPPLEMENTARY:["su","Supplementary source","Not an official source. Shown for convenience only."],UNVERIFIED:["un","Unverified","The origin of this file is not confirmed."],SUPERSEDED:["su","Superseded","Replaced by a newer document. Kept for history."],SOURCE_UNAVAILABLE:["un","Source unavailable","The last check failed. We do not pretend it worked."]};
var D={documents:[],schools:[],calendar:[]};
var CLS_SUB={6:["English","Hindi","Urdu","Mathematics","Science","Social Science","Sanskrit","Computer"],
7:["English","Hindi","Urdu","Mathematics","Science","Social Science","Sanskrit","Computer"],
8:["English","Hindi","Urdu","Mathematics","Science","Social Science","Sanskrit","Computer"],
9:["English","Hindi","Urdu","Mathematics","Science","Social Science","Information Technology"],
10:["English","Hindi","Urdu","Mathematics","Science","Social Science","Information Technology"],
11:["English","Physics","Chemistry","Mathematics","Biology","Computer Science","Economics","Accountancy","Business Studies","History","Political Science"],
12:["English","Physics","Chemistry","Mathematics","Biology","Computer Science","Economics","Accountancy","Business Studies","History","Political Science"]};
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function qs(){var p=new URLSearchParams(location.search),o={};p.forEach(function(v,k){o[k]=v});return o}
function setqs(o){var p=new URLSearchParams();Object.keys(o).forEach(function(k){if(o[k])p.set(k,o[k])});history.replaceState(null,"",location.pathname+(p.toString()?"?"+p:""))}
function get(u){return fetch(u).then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return null})}
function load(){var ps=[get("data/documents.json"),get("data/schools.json"),get("data/calendar.json")];if(SITE.demo)ps.push(get("data/demo.json"));
 return Promise.all(ps).then(function(r){D.documents=r[0]||[];D.schools=r[1]||[];D.calendar=r[2]||[];if(r[3]){D.documents=D.documents.concat(r[3].documents);D.schools=D.schools.concat(r[3].schools);D.calendar=D.calendar.concat(r[3].calendar)}})}
function empty(t,m){var art=t.toLowerCase().indexOf("search")>-1||t.toLowerCase().indexOf("type what")>-1?"empty-search.svg":"empty-documents.svg";return'<div class="empty"><img src="assets/img/'+art+'" alt="" width="112" height="112" loading="lazy"><b>'+t+'</b><p>'+m+'</p></div>'}
function badge(s,demo){if(demo)return'<span class="bd su">Demo sample — not real data</span><p class="why">Invented to show the design. Real records show a verification label here.</p>';var x=ST[s]||ST.UNVERIFIED;return'<span class="bd '+x[0]+'">'+x[1]+'</span><p class="why">'+x[2]+'</p>'}
var n=0;
function card(d){n++;var id="d"+n,url=d.url&&/^https:\/\//.test(d.url)?d.url:null,t=T[d.type];
 return'<article class="card">'+(d.demo?'<span class="tag">DEMO DATA</span>':'')+'<h3>'+esc(d.title)+'</h3><div class="meta">'+(d.cls?'<span>Class '+d.cls+'</span>':'')+(d.subject?'<span>'+esc(d.subject)+'</span>':'')+(d.year?'<span>'+esc(d.year)+'</span>':'')+'<span>'+t[0]+'</span></div><p class="m"><b>Source:</b> '+esc(d.source)+'</p>'+badge(d.status,d.demo)+'<p class="m">Last updated: '+esc(d.updated||"Not available")+'</p>'+
 (d.type==="scholarships"?'<p class="m"><b>Eligibility:</b> '+esc(d.eligibility||"See official notice")+'<br><b>Apply:</b> '+esc(d.start||"?")+' to '+esc(d.last_date||"?")+' · '+(d.scheme_state==="closed"?"<b>Closed</b>":"Open")+'</p>':'')+
 (d.type==="scholarships"?(url?'<a class="btn apply" href="'+esc(d.apply_url||url)+'" rel="noopener" target="_blank">Apply Now →</a>':'<p class="m">Apply link: not available.</p>'):(url?'<a class="btn" href="viewer.html?u='+encodeURIComponent(url)+'&amp;t='+encodeURIComponent(d.title)+'">Open here</a>':'<p class="m">Official link: not available'+(d.demo?" (demo record)":"")+'.</p>'))+
 '<button class="lk" data-det="'+id+'" aria-expanded="false">View details</button><div class="det" id="'+id+'">'+(d.type==="scholarships"?'<b>Documents needed:</b> '+esc((d.documents||["See official notice"]).join(", "))+'<br>':'')+'<b>Record ID:</b> '+esc(d.id)+'<br><b>Mistake?</b> <a href="contact.html">Report incorrect information</a></div></article>'}
function words(d){return(d.title+" "+T[d.type][0]+" "+T[d.type][4]+" "+(d.subject||"")+" "+(d.cls?"class "+d.cls:"")+" "+(d.year||"")+" "+d.source).toLowerCase()}
var STOP=["for","the","of","a","an","and","in","to","on","my"];
function match(h,q){return q.toLowerCase().split(/\s+/).filter(function(w){return w&&STOP.indexOf(w)<0}).every(function(w){w=w.replace(/s$/,"");return h.indexOf(w)>-1})}
function docs(type,f){return D.documents.filter(function(d){return(!type||d.type===type)&&(!(type==="scholarships")||f.closed==="1"||d.scheme_state!=="closed")&&(!f.c||!d.cls||d.cls==f.c)&&(!f.s||d.subject===f.s)&&(!f.y||d.year===f.y)&&(!f.k||d.type===f.k)&&(!f.q||match(words(d),f.q))}).sort(function(a,b){return(b.updated||"")>(a.updated||"")?1:-1})}
function SUB(c){return c?(c<11?["English","Hindi","Urdu","Mathematics","Science","Social Science"]:["English","Physics","Chemistry","Mathematics","Biology","Economics"]):["English","Hindi","Urdu","Mathematics","Science","Social Science","Physics","Chemistry","Biology","Economics"]}
function opts(a,v,all){return'<option value="">'+all+'</option>'+a.map(function(x){return'<option'+(String(v)===String(x)?" selected":"")+'>'+x+'</option>'}).join("")}
var lim=12;
function browse(type){
 var f=qs();
 if(type==="syllabus"&&!f.c){
  APP.innerHTML=classPicker("syllabus.html","Which class syllabus do you need?","Choose a class to see its subjects and syllabus.")+
   '<section class="sec"><div class="sh"><div><h2>All classes at a glance</h2><p>Subjects in each class.</p></div></div>'+
   CL.map(function(c){return chart(c)}).join("")+'</section>';
  return;
 }
if(f.s&&SUB(f.c?+f.c:0).indexOf(f.s)<0)f.s="";var hs=type==="syllabus"||type==="papers"||type==="library",t=T[type]||["PDF Library","","","Every document in one searchable place."];
 APP.innerHTML='<div class="panel"><div class="fr"><div><span class="lbl">Class</span><div class="chips">'+[""].concat(CL).map(function(c){return'<button class="chip" data-c="'+c+'" aria-pressed="'+(String(f.c||"")===String(c))+'">'+(c?"Class "+c:"All")+'</button>'}).join("")+'</div></div>'+(hs?'<div><label class="lbl" for="fs">Subject</label><select id="fs" data-k="s">'+opts(SUB(f.c?+f.c:0),f.s,"All subjects")+'</select></div>':'<div></div>')+'<div><label class="lbl" for="fy">Year</label><select id="fy" data-k="y">'+opts(YRS,f.y,"All years")+'</select></div></div>'+(type==="library"?'<label class="lbl" style="margin-top:14px" for="fk">Category</label><select id="fk" data-k="k"><option value="">All categories</option>'+Object.keys(T).map(function(k){return'<option value="'+k+'"'+(f.k===k?" selected":"")+'>'+T[k][0]+'</option>'}).join("")+'</select>':'')+'<label class="lbl" style="margin-top:14px" for="fq">Search within this list</label><input class="in" id="fq" type="search" value="'+esc(f.q||"")+'" placeholder="e.g. mathematics 2024"><p style="margin:12px 0 0"><button class="lk" data-clear="1">Clear filters</button></p></div><div id="res" aria-live="polite"></div>';
 res(type)}
function res(type){var f=qs(),r=docs(type==="library"?"":type,f),el=document.getElementById("res");
 var sum=[f.c?"Class "+f.c:"All classes",f.s||null,f.y||"All years"].filter(Boolean).join(" · ");
 if(type==="scholarships")sum+=' · <a class="lk" href="?closed='+(f.closed==="1"?"0":"1")+'">'+(f.closed==="1"?"Hide closed schemes":"Show closed schemes")+'</a>';
 el.innerHTML='<p class="m" style="margin-bottom:12px"><b>'+r.length+' '+(r.length==1?"result":"results")+'</b> — '+sum+'</p>'+(r.length?'<div class="grid g2">'+r.slice(0,lim).map(card).join("")+'</div>'+(r.length>lim?'<p style="text-align:center"><button class="btn alt" data-more="1">Show more</button></p>':''):empty("No documents found",D.documents.length?"Nothing matches these filters. Try another class, subject or year, or clear the filters.":"No official records have been published here yet. We never show made-up documents."))}
function ev(x){var d=new Date(x.date+"T00:00");return'<div class="ev"><b>'+d.toLocaleDateString("en-IN",{day:"numeric",month:"short"})+'</b><span>'+esc(x.title)+(x.demo?' <span class="tag">DEMO</span>':'')+'</span></div>'}
function calendar(){var o=qs(),now=new Date(),y=+(o.y||now.getFullYear()),m=+(o.m||now.getMonth()+1);
 var first=new Date(y,m-1,1).getDay(),dim=new Date(y,m,0).getDate(),es=D.calendar.filter(function(x){return x.date.slice(0,7)===y+"-"+("0"+m).slice(-2)}).sort(function(a,b){return a.date<b.date?-1:1});
 var g=["S","M","T","W","T","F","S"].map(function(d){return'<div class="h">'+d+'</div>'}).join("");for(var i=0;i<first;i++)g+='<div style="visibility:hidden"></div>';
 for(var d=1;d<=dim;d++){var e=es.filter(function(x){return +x.date.slice(8)===d})[0];g+='<div class="'+(e?"e "+e.kind:"")+'">'+d+(e?"<i></i>":"")+'</div>'}
 var pm=m==1?[y-1,12]:[y,m-1],nm=m==12?[y+1,1]:[y,m+1];
 APP.innerHTML='<div class="panel"><div class="sh"><a class="btn alt" href="?y='+pm[0]+'&m='+pm[1]+'">← Prev</a><h2>'+new Date(y,m-1,1).toLocaleString("en",{month:"long",year:"numeric"})+'</h2><a class="btn alt" href="?y='+nm[0]+'&m='+nm[1]+'">Next →</a></div><p class="m" style="margin-bottom:10px">Red = holiday · Amber = exam · Blue = academic event</p><div class="cal">'+g+'</div></div><div class="panel"><span class="lbl">This month</span>'+(es.length?es.map(ev).join(""):empty("No events listed for this month","Official holiday and calendar records will appear here."))+'</div>'}
function schools(){var f=qs();APP.innerHTML='<div class="panel"><div class="fr" style="grid-template-columns:1fr 1fr"><div><label class="lbl" for="sd">District</label><select id="sd" data-k="d">'+opts(DIST,f.d,"All 10 districts")+'</select></div><div><label class="lbl" for="sn">School name</label><input class="in" id="sn" type="search" value="'+esc(f.q||"")+'" placeholder="Search"></div></div></div><div id="res"></div>';sres()}
function sres(){var f=qs(),r=D.schools.filter(function(s){return(!f.d||s.district===f.d)&&(!f.q||s.name.toLowerCase().indexOf(f.q.toLowerCase())>-1)});
 document.getElementById("res").innerHTML='<p class="m" style="margin-bottom:12px"><b>'+r.length+' '+(r.length==1?"school":"schools")+'</b></p>'+(r.length?'<div class="grid g2">'+r.slice(0,lim).map(function(s){return'<article class="card">'+(s.demo?'<span class="tag">DEMO DATA</span>':'')+'<h3>'+esc(s.name)+'</h3><div class="meta"><span>District: '+esc(s.district)+'</span><span>'+esc(s.level||"")+'</span><span>UDISE: '+esc(s.udise||"Not available")+'</span></div>'+badge(s.status,s.demo)+'<p class="m"><b>Head of school:</b> '+esc(s.head||"Not publicly available")+'<br><b>Contact:</b> '+esc(s.phone||"Not publicly available")+'<br><b>Source:</b> '+esc(s.source)+' · Updated '+esc(s.updated||"n/a")+'</p></article>'}).join("")+'</div>'+(r.length>lim?'<p style="text-align:center"><button class="btn alt" data-more="1">Show more</button></p>':''):empty("No schools found","School records are published only when an official source supports them."))}
function section(title,sub,href,items,render,msg){return'<section class="sec"><div class="sh"><div><h2>'+title+'</h2><p>'+sub+'</p></div>'+(href?'<a class="lk" href="'+href+'">See all →</a>':'')+'</div>'+(items.length?'<div class="grid g3">'+items.map(render).join("")+'</div>':empty("Nothing here yet",msg))+'</section>'}
function myClass(){try{return localStorage.getItem("jsh_cls")||""}catch(e){return ""}}
function setClass(c){try{localStorage.setItem("jsh_cls",c)}catch(e){}}
function classPicker(href,title,sub){
 return '<section class="sec"><div class="sh"><div><h2>'+title+'</h2><p>'+sub+'</p></div></div><div class="chips cls-pick">'+
  CL.map(function(c){return '<button class="chip'+(String(myClass())===String(c)?" on":"")+'" data-cls="'+c+'" data-go="'+href+'">Class '+c+'</button>'}).join("")+
 '</div></section>';
}
function chart(cls){
 var subs=CLS_SUB[cls]||CLS_SUB[10];
 return '<div class="panel"><h3 style="margin:0 0 10px;font-size:16px">Class '+cls+' subjects</h3>'+
  '<div class="chart">'+subs.map(function(x){return '<div class="crow"><b>'+esc(x)+'</b><span>Official syllabus →</span></div>'}).join("")+'</div>'+
  '<p class="m" style="margin-top:12px">Chapter-wise syllabus PDF for each subject is on the JKBOSE website. Open it here:</p>'+
  '<p style="margin-top:8px"><a class="btn" href="viewer.html?u='+encodeURIComponent("https://jkbose.jk.gov.in")+'&amp;t='+encodeURIComponent("JKBOSE syllabus Class "+cls)+'">Open JKBOSE syllabus</a></p></div>';
}
function home(){
 var now=new Date(), today=now.toISOString().slice(0,10), y=now.getFullYear();
 var years=[y,y+1], cur=+(qs().hy||y);
 var list=D.calendar.filter(function(x){return String(x.date).slice(0,4)===String(cur)}).sort(function(a,b){return a.date<b.date?-1:1});
 var up=list.filter(function(x){return x.date>=today});
 APP.innerHTML=
 classPicker("library.html","Which class are you in?","Pick your class once — we remember it on this phone.")+
 '<section class="sec"><div class="sh"><div><h2>Holidays '+cur+'</h2><p>Government holidays and school dates for '+cur+'.</p></div><a class="lk" href="calendar.html">Open calendar →</a></div>'+
 '<div class="chips yrtabs">'+years.map(function(v){return '<a class="chip'+(v===cur?' on':'')+'" href="?hy='+v+'">'+v+'</a>'}).join("")+'</div>'+
 '<div class="panel">'+(up.length?up.map(ev).join(""):empty("No upcoming holidays listed for "+cur,"The government holiday list for this year is not published yet. Past dates are in the calendar."))+'</div></section>'+
 '<section class="sec"><div class="sh"><div><h2>What do you need?</h2><p>Tap a card below.</p></div></div><div class="tiles">'+Object.keys(T).map(function(k){return '<a class="tile" href="'+T[k][1]+'"><img src="assets/img/'+T[k][2]+'.svg" alt="" width="44" height="44" loading="lazy"><b>'+T[k][0]+'</b><span>'+T[k][3]+'</span></a>'}).join("")+'<a class="tile" href="calendar.html"><img src="assets/img/icon-calendar.svg" alt="" width="44" height="44" loading="lazy"><b>Holidays &amp; Calendar</b><span>Holidays, exams and academic dates.</span></a><a class="tile" href="library.html"><img src="assets/img/icon-pdf-library.svg" alt="" width="44" height="44" loading="lazy"><b>PDF Library</b><span>Browse all available documents in one place.</span></a></div></section>';
}
function searchPage(){var q=(qs().q||"").trim();APP.innerHTML='<form class="sb" style="border:1px solid var(--bd);margin-bottom:20px" action="search.html"><input name="q" type="search" list="sug" value="'+esc(q)+'" placeholder="Search e.g. Class 10 Mathematics" aria-label="Search"><button class="btn" type="submit">Search</button></form><div id="res"></div>';
 var el=document.getElementById("res");if(!q){el.innerHTML=empty("Type what you are looking for","Try: Class 12 Physics syllabus · Winter vacation notice · Scholarship for students");return}
 var d=D.documents.filter(function(x){return match(words(x),q)}),s=D.schools.filter(function(x){return match((x.name+" "+x.district+" school").toLowerCase(),q)}),c=D.calendar.filter(function(x){return match((x.title+" "+x.kind+" calendar holiday").toLowerCase(),q)});
 var tot=d.length+s.length+c.length;
 el.innerHTML='<p class="m" style="margin-bottom:12px"><b>'+tot+' '+(tot==1?"result":"results")+'</b> for “'+esc(q)+'”</p>'+(tot?(d.length?'<h2 style="margin:8px 0 12px">Documents</h2><div class="grid g2">'+d.slice(0,lim).map(card).join("")+'</div>':'')+(c.length?'<h2 style="margin:20px 0 8px">Calendar</h2><div class="panel">'+c.map(ev).join("")+'</div>':'')+(s.length?'<h2 style="margin:20px 0 12px">Schools</h2><div class="grid g2">'+s.slice(0,lim).map(function(x){return'<article class="card"><h3>'+esc(x.name)+'</h3><p class="m">'+esc(x.district)+' · '+badge(x.status).replace(/<p.*$/,"")+'</p></article>'}).join("")+'</div>':''):empty("No results","We did not find anything for that. Try fewer or simpler words, e.g. “class 10 maths”. We never show made-up results."))}
function homeInit(){var f=document.getElementById("qf");if(f)f.addEventListener("submit",function(e){e.preventDefault();var c=document.getElementById("hc").value,t=document.getElementById("ht").value;location.href=t+(c?"?c="+c:"")})}
document.addEventListener("click",function(e){var cp=e.target.closest("[data-cls]");if(cp){setClass(cp.dataset.cls);var go=cp.dataset.go||"library.html";location.href=go+(go.indexOf("?")>-1?"&":"?")+"c="+cp.dataset.cls;return}
 var t=e.target.closest("[data-det],[data-c],[data-more],[data-clear]");if(!t)return;var d=t.dataset;
 if(d.det){var o=document.getElementById(d.det).classList.toggle("o");t.setAttribute("aria-expanded",o);t.textContent=o?"Hide details":"View details";return}
 if(d.more){lim+=12;PAGE==="schools"?sres():res(PAGE);return}
 var f=qs();if(d.clear)f={};else{f.c=d.c;f.s=""}setqs(f);lim=12;browse(PAGE)});
document.addEventListener("change",function(e){var k=e.target.dataset.k;if(!k)return;var f=qs();f[k]=e.target.value;setqs(f);lim=12;PAGE==="schools"?sres():browse(PAGE)});
document.addEventListener("input",function(e){var f=qs();if(e.target.id==="fq"){f.q=e.target.value;setqs(f);lim=12;res(PAGE)}if(e.target.id==="sn"){f.q=e.target.value;setqs(f);lim=12;sres()}});
var R={syllabus:1,papers:1,results:1,dates:1,notices:1,scholarships:1,library:1};
load().then(function(){var dm=document.getElementById("demo");if(dm&&!SITE.demo)dm.hidden=true;
 if(PAGE==="home"){home();homeInit()}else if(R[PAGE])browse(PAGE);else if(PAGE==="calendar")calendar();else if(PAGE==="schools")schools();else if(PAGE==="search")searchPage();
 else if(document.getElementById("fb")&&window.initFeedback)window.initFeedback(qs())});
})();
