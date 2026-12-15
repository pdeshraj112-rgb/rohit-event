(function(){
"use strict";
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=t=>String(t).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const WA="917309312028";

// failed images fall back to the gold placeholder behind them
document.addEventListener("error",e=>{if(e.target.tagName==="IMG")e.target.classList.add("fail")},true);
$("#yr").textContent=new Date().getFullYear();

// navigation
const nav=$("#nav"),burger=$("#burger"),menu=$("#menu");
const onScroll=()=>nav.classList.toggle("solid",scrollY>40);onScroll();addEventListener("scroll",onScroll,{passive:true});
const setMenu=o=>{menu.classList.toggle("open",o);burger.setAttribute("aria-expanded",o);burger.firstElementChild.className=o?"fa-solid fa-xmark":"fa-solid fa-bars"};
burger.onclick=()=>setMenu(!menu.classList.contains("open"));
$$("a",menu).forEach(a=>a.onclick=()=>setMenu(false));
addEventListener("keydown",e=>{if(e.key==="Escape")setMenu(false)});

// gallery
const tiles=$$("#grid .tile");let current=[],idx=0;
$$("#chips button").forEach(b=>b.onclick=()=>{
  $$("#chips button").forEach(x=>x.classList.toggle("on",x===b));
  tiles.forEach(t=>t.classList.toggle("hide",b.dataset.cat!=="all"&&!JSON.parse(t.dataset.cats).includes(b.dataset.cat)));
});
$$(".tabs button").forEach(b=>b.onclick=()=>{
  $$(".tabs button").forEach(x=>{x.classList.toggle("on",x===b);x.setAttribute("aria-selected",x===b)});
  $("#insp").hidden=b.dataset.set!=="insp";$("#work").hidden=b.dataset.set!=="work";
});
fetch("/api/our-work").then(r=>r.json()).then(list=>{
  if(!list.length)return;$("#workEmpty").hidden=true;
  $("#workGrid").innerHTML=list.map(i=>`<button class="tile" data-cats='${esc(JSON.stringify([i.cat]))}' data-full="${esc(i.src)}" aria-label="Open photo: ${esc(i.alt)}"><img src="${esc(i.src)}" alt="${esc(i.alt)}" loading="lazy"></button>`).join("");
  const cats=[...new Set(list.map(i=>i.cat))];
  $("#workChips").innerHTML=`<button class="on" data-cat="all">All</button>`+cats.map(c=>`<button data-cat="${esc(c)}">${esc(c)}</button>`).join("");
  $$("#workChips button").forEach(b=>b.onclick=()=>{
    $$("#workChips button").forEach(x=>x.classList.toggle("on",x===b));
    $$("#workGrid .tile").forEach(t=>t.classList.toggle("hide",b.dataset.cat!=="all"&&!JSON.parse(t.dataset.cats).includes(b.dataset.cat)));
  });
}).catch(()=>{});
const lb=$("#lb"),lbImg=$("#lbImg");
function show(){const t=current[idx];lbImg.src=t.dataset.full;lbImg.alt=$("img",t)?.alt||""}
document.addEventListener("click",e=>{
  const t=e.target.closest(".tile");if(!t)return;
  current=$$(".tile",t.parentElement).filter(x=>!x.classList.contains("hide"));idx=current.indexOf(t);show();lb.showModal();
});
const step=d=>{idx=(idx+d+current.length)%current.length;show()};
$("#lbX").onclick=()=>lb.close();$("#lbP").onclick=()=>step(-1);$("#lbN").onclick=()=>step(1);
lb.addEventListener("click",e=>{if(e.target===lb)lb.close()});
lb.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")step(-1);if(e.key==="ArrowRight")step(1)});

// booking
const form=$("#bookForm"),budget=$("#budget"),discuss=$("#discuss"),status=$("#status");
form.event_date.min=new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,10);
discuss.onchange=()=>{budget.disabled=discuss.checked;if(discuss.checked)budget.value=""};
$$("[data-budget=discuss]").forEach(a=>a.addEventListener("click",()=>{discuss.checked=true;discuss.onchange()}));
const setErr=(name,msg)=>{
  const f=form.elements[name],box=f&&f.closest?f.closest("label")?.querySelector(".err"):null;
  const holder=name==="services"?$('[data-for="services"]'):name==="budget"?$("#budget").closest("label").querySelector(".err"):box;
  if(holder)holder.textContent=msg||"";if(f&&f.classList)f.classList.toggle("invalid",!!msg);
};
function collect(){return{name:form.name.value,phone:form.phone.value,event_type:form.event_type.value,event_date:form.event_date.value,
  venue:form.venue.value,budget:discuss.checked?"Discuss Budget":(budget.value.trim()?"₹"+budget.value.trim().replace(/^₹/,""):""),
  services:$$("[name=services]:checked").map(x=>x.value),details:form.details.value}}
function localCheck(d){const e={};
  if(d.name.trim().length<2)e.name="Please enter your full name.";
  if(!/^\+?[0-9][0-9\s-]{8,14}$/.test(d.phone.trim()))e.phone="Enter a valid mobile number.";
  if(!d.event_type)e.event_type="Please select an event type.";
  if(!d.event_date)e.event_date="Please choose the event date.";
  if(d.venue.trim().length<3)e.venue="Please enter the venue or location.";
  if(!d.budget)e.budget="Enter your budget or choose Discuss Budget.";
  if(!d.services.length)e.services="Select at least one service.";return e}
function fallbackUrl(d){const m="NEW EVENT BOOKING – ROHIT EVENT\n\nCustomer Name: "+d.name+"\nMobile Number: "+d.phone+"\nEvent Type: "+d.event_type+"\nEvent Date: "+d.event_date+"\nVenue: "+d.venue+"\nBudget: "+d.budget+"\nServices Required: "+d.services.join(", ")+"\nAdditional Requirements: "+(d.details||"None")+"\n\nPlease contact this customer regarding the event booking.";
  return "https://wa.me/"+WA+"?text="+encodeURIComponent(m)}
form.addEventListener("submit",async e=>{
  e.preventDefault();["name","phone","event_type","event_date","venue","budget","services"].forEach(n=>setErr(n,""));
  const d=collect(),errs=localCheck(d);
  if(Object.keys(errs).length){Object.entries(errs).forEach(([k,v])=>setErr(k,v));status.textContent="Please fix the highlighted fields.";
    (form.querySelector(".invalid")||$('[data-for="services"]')).scrollIntoView({block:"center",behavior:"smooth"});return}
  status.textContent="Preparing your WhatsApp message…";let url;
  try{const r=await fetch("/api/booking",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)});const j=await r.json();
    if(!r.ok){Object.entries(j.errors||{}).forEach(([k,v])=>setErr(k,v));status.textContent="Please fix the highlighted fields.";return}url=j.url}
  catch(_){url=fallbackUrl(d)}
  status.textContent="WhatsApp is opening with your details. Press Send there to confirm your enquiry.";
  const w=window.open(url,"_blank","noopener");if(!w)location.href=url;
});

// reviews
const stars=n=>"★".repeat(n)+"☆".repeat(5-n);
function renderReviews(list){const el=$("#revList");
  el.innerHTML=list.length?list.map(r=>`<article class="rev"><div class="st" aria-label="${r.rating} out of 5">${stars(r.rating)}</div><p>${esc(r.text)}</p><small>${esc(r.name)} · ${esc(r.date||"")}</small></article>`).join("")
  :`<div class="empty"><i class="fa-regular fa-comment-dots"></i><p>No reviews yet. Worked with us? Be the first to share your experience.</p></div>`}
const loadReviews=()=>fetch("/api/reviews").then(r=>r.json()).then(renderReviews).catch(()=>renderReviews([]));loadReviews();
$("#revForm").addEventListener("submit",async e=>{
  e.preventDefault();const f=e.target,s=$("#revStatus"),rt=f.querySelector("[name=rating]:checked");
  const d={name:f.name.value,text:f.text.value,rating:rt?rt.value:0};
  if(d.name.trim().length<2||d.text.trim().length<10||!rt){s.textContent="Enter your name, choose a rating and write at least 10 characters.";return}
  try{const r=await fetch("/api/reviews",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)});const j=await r.json();
    if(!r.ok){s.textContent=j.error||"Could not submit.";return}f.reset();s.textContent="Thank you. Your review is now visible.";loadReviews()}
  catch(_){s.textContent="Could not submit right now. Please try again."}
});
})();
