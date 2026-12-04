// Runs site/assets/js/app.js against a minimal DOM stub and prints rendered output as JSON.
const fs=require('fs'),vm=require('vm');
function run(page,search,demo){return new Promise(res=>{const els={};
 const mk=id=>els[id]||(els[id]={id,innerHTML:"",dataset:{},hidden:false,classList:{toggle(){return true}},addEventListener(){}});
 const ctx={window:{SITE:{demo}},document:{body:{dataset:{page}},getElementById:mk,addEventListener(){}},location:{search,pathname:"/x"},history:{replaceState(){}},URLSearchParams,Date,encodeURIComponent,
  fetch:u=>fs.existsSync('site/'+u)?Promise.resolve({ok:true,json:()=>Promise.resolve(JSON.parse(fs.readFileSync('site/'+u)))}):Promise.resolve({ok:false})};
 vm.createContext(ctx);vm.runInContext(fs.readFileSync('site/assets/js/app.js','utf8'),ctx);
 setTimeout(()=>res((els.app||{}).innerHTML+" "+(els.res||{}).innerHTML),80)})}
(async()=>{const o={};
 o.syllabus_c10_maths=await run("syllabus","?c=10&s=Mathematics",true);
 o.papers_c10_maths=await run("papers","?c=10&s=Mathematics",true);
 o.papers_c10_maths_2024=await run("papers","?c=10&s=Mathematics&y=2024-25",true);
 o.library_nomatch=await run("library","?q=zzzz",true);
 o.search_physics=await run("search","?q=Class+12+Physics+syllabus",true);
 o.search_scholarship=await run("search","?q=Scholarship+for+students",true);
 o.search_winter=await run("search","?q=winter+vacation+notice",true);
 o.search_empty=await run("search","",true);
 o.schools_jammu=await run("schools","?d=Jammu",true);
 o.calendar_dec=await run("calendar","?y=2026&m=12",true);
 o.home_demo=await run("home","",true);
 o.home_real_empty=await run("home","",false);
 o.syllabus_real_empty=await run("syllabus","",false);
 for(const p of["results","dates","notices","scholarships","library"])o["page_"+p]=await run(p,"",true);
 console.log(JSON.stringify(o));})();
