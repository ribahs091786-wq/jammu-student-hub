/* Student feedback form + request status, using Firebase REST (no SDK).
   NOT TESTED against a live Firebase project. See docs/FIREBASE_SETUP.md. */
(function(){
"use strict";
var C=(window.SITE||{}).firebase||{},ok=!!(C.apiKey&&C.databaseURL),KEY="jsh_fb_auth";
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function store(v){try{if(v===undefined)return JSON.parse(localStorage.getItem(KEY)||"null");localStorage.setItem(KEY,JSON.stringify(v))}catch(e){return null}}
function post(u,b){return fetch(u,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)}).then(function(r){if(!r.ok)throw new Error("auth");return r.json()})}
function auth(){var a=store();var now=Date.now();
 if(a&&a.exp>now+60000)return Promise.resolve(a);
 var p=a&&a.refresh?fetch("https://securetoken.googleapis.com/v1/token?key="+C.apiKey,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:"grant_type=refresh_token&refresh_token="+encodeURIComponent(a.refresh)}).then(function(r){if(!r.ok)throw new Error("auth");return r.json()}).then(function(j){return{uid:j.user_id,token:j.id_token,refresh:j.refresh_token,exp:now+j.expires_in*1000}})
 :post("https://identitytoolkit.googleapis.com/v1/accounts:signUp?key="+C.apiKey,{returnSecureToken:true}).then(function(j){return{uid:j.localId,token:j.idToken,refresh:j.refreshToken,exp:now+j.expiresIn*1000}});
 return p.then(function(x){store(x);return x})}
function rid(){return Date.now().toString(36)+Math.random().toString(36).slice(2,8)}
function mine(el){if(!ok)return;auth().then(function(a){return fetch(C.databaseURL.replace(/\/$/,"")+"/submissions/"+a.uid+".json?auth="+a.token)}).then(function(r){return r.json()}).then(function(d){
 var k=Object.keys(d||{});el.innerHTML=k.length?k.sort().reverse().map(function(i){var x=d[i];return'<div class="card" style="margin-bottom:10px"><span class="tag">'+esc(x.type)+' · '+esc(x.status)+'</span><p class="m">'+esc(x.message)+'</p>'+(x.admin_reply?'<p><b>Reply:</b> '+esc(x.admin_reply)+'</p>':'<p class="m">No reply yet.</p>')+'</div>'}).join(""):'<p class="m">You have not sent any requests from this device.</p>'}).catch(function(){el.innerHTML='<p class="m">Could not load your requests right now.</p>'})}
window.initFeedback=function(q){var el=document.getElementById("fb"),kind=el.dataset.kind||"error_report";
 el.innerHTML=(ok?'':'<div class="note">Live messaging is not switched on yet. Your message will open as a prefilled GitHub issue instead'+((window.SITE||{}).issuesUrl?'.':' once the project owner adds the issues link in site/config.js.')+'</div>')+
 '<form id="ff" class="panel"><label class="lbl" for="ft">What do you want to do?</label><select id="ft"><option value="error_report">Report incorrect information</option><option value="support">Ask for help</option><option value="review">Leave a review</option><option value="source_suggestion">Suggest an official source</option></select>'+
 '<label class="lbl" for="fr" style="margin-top:14px">Page or record (optional)</label><input class="in" id="fr" maxlength="190" value="'+esc(q.ref||"")+'">'+
 '<label class="lbl" for="fg" style="margin-top:14px">Rating (reviews only)</label><select id="fg"><option value="">No rating</option><option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select>'+
 '<label class="lbl" for="fm" style="margin-top:14px">Your message</label><textarea id="fm" maxlength="1500" required></textarea>'+
 '<label class="lbl" for="fc" style="margin-top:14px">Contact (optional — do not share children’s personal details)</label><input class="in" id="fc" maxlength="120">'+
 '<p style="margin-top:14px"><button class="btn" type="submit">'+(ok?"Send":"Open as GitHub issue")+'</button></p><p id="fs" class="m" role="status"></p></form>'+(ok?'<h2>Your requests on this device</h2><div id="mine"></div>':'');
 document.getElementById("ft").value=kind;
 var f=document.getElementById("ff"),s=document.getElementById("fs");
 f.addEventListener("submit",function(e){e.preventDefault();var m=document.getElementById("fm").value.trim();if(m.length<5){s.textContent="Please write at least 5 characters.";return}
  var o={type:document.getElementById("ft").value,message:m,created_at:Date.now(),status:"new"},r=document.getElementById("fr").value.trim(),g=document.getElementById("fg").value,c=document.getElementById("fc").value.trim();
  if(r)o.record_id=r;if(g&&o.type==="review")o.rating=+g;if(c)o.contact=c;
  if(!ok){var u=(window.SITE||{}).issuesUrl;if(!u){s.textContent="Cannot send yet: the site owner has not configured messaging.";return}
   window.open(u+"?title="+encodeURIComponent("["+o.type+"] "+(r||"site feedback"))+"&body="+encodeURIComponent(m+(c?"\n\nContact: "+c:"")),"_blank","noopener");s.textContent="GitHub opened in a new tab. Press Submit there.";return}
  s.textContent="Sending…";auth().then(function(a){return fetch(C.databaseURL.replace(/\/$/,"")+"/submissions/"+a.uid+"/"+rid()+".json?auth="+a.token,{method:"PUT",body:JSON.stringify(o)})}).then(function(x){if(!x.ok)throw 0;s.textContent="Thank you. Your message was sent.";f.reset();mine(document.getElementById("mine"))}).catch(function(){s.textContent="Sorry, sending failed. Please try again later."})});
 if(ok)mine(document.getElementById("mine"))}
})();
