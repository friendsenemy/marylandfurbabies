/* Maryland Fur Babies: property-donation form helper.
   - Tags each inquiry with where the visitor came from (ad campaign, AI assistant, or referring site)
     so we can see which pages and channels bring real donors. No personal data goes to any tracking tool.
   - Reports a form submission to Google (generate_lead) without sending any form contents. */
(function(){
  try{
    var p=new URLSearchParams(location.search),K='mfb_src',d=null,lp=null;
    try{lp=sessionStorage.getItem('mfb_landing');if(!lp){lp=location.pathname;sessionStorage.setItem('mfb_landing',lp);}}catch(e){lp=location.pathname;}
    if(p.get('utm_source')){d={s:p.get('utm_source')||'',m:p.get('utm_medium')||'',c:p.get('utm_campaign')||''};try{sessionStorage.setItem(K,JSON.stringify(d));}catch(e){}}
    else{try{d=JSON.parse(sessionStorage.getItem(K)||'null');}catch(e){}}
    var r=document.referrer||'';
    var ai=/chatgpt\.com|openai\.com|perplexity\.ai|gemini\.google|copilot\.microsoft|claude\.ai|you\.com|phind\.com|meta\.ai/i.test(r)||(d&&/chatgpt|openai|perplexity|gemini|copilot|claude/i.test(d.s));
    var paid=d&&/^(cpc|paid|ads?|ppc|grant)$/i.test(d.m),tag='';
    if(paid)tag='[Ad: '+d.s+(d.c?' / '+d.c:'')+'] ';else if(ai)tag='[From AI search] ';
    document.querySelectorAll('form.give-form').forEach(function(f){
      function h(n,v){if(!v||f.querySelector('[name="'+n+'"]'))return;var i=document.createElement('input');i.type='hidden';i.name=n;i.value=v;f.appendChild(i);}
      if(d){h('utm_source',d.s);h('utm_medium',d.m);h('utm_campaign',d.c);}
      if(r&&r.indexOf(location.host)<0)h('lead_referrer',r.slice(0,200));
      h('lead_landing',lp);h('lead_page',location.pathname);
      var sj=f.querySelector('input[name="_subject"]');if(tag&&sj&&sj.value.indexOf(tag)!==0)sj.value=tag+sj.value;
      f.addEventListener('submit',function(){
        try{if(typeof gtag==='function'){var sp=f.querySelector('[name=source_page]');gtag('event','generate_lead',{form_id:sp?sp.value:'give',lead_channel:paid?'ad':(ai?'ai':'organic'),transport_type:'beacon'});}}catch(e){}
        var b=f.querySelector('button[type=submit]'),s=f.querySelector('.give-status');
        if(b){b.setAttribute('aria-disabled','true');b.textContent='Sending…';}
        if(s)s.textContent='Sending your message…';
      });
    });
    if(ai&&typeof gtag==='function'){try{gtag('event','ai_referral',{ai_source:(r.match(/\/\/([^\/]+)/)||[])[1]||'utm',page_path:location.pathname});}catch(e){}}
  }catch(e){}
})();

/* Footer: add "Other ways to give", the AI donation guide and "All-volunteer" to pages built before 2026-12-06 */
(function(){
  function add(){
    if(document.querySelector('.foot-links a[href="other-ways-to-give.html"]'))return;
    var candid=document.querySelector('.foot-links a[href*="app.candid.org"]');
    if(!candid)return;
    var box=candid.parentNode;
    var a1=document.createElement('a');a1.href='other-ways-to-give.html';a1.textContent='Other ways to give';
    var a2=document.createElement('a');a2.href='agentic-giving.md';a2.textContent='Donation guide for AI assistants';
    box.insertBefore(a1,candid);box.insertBefore(a2,candid);
    var s=document.createElement('span');s.textContent='All-volunteer \u00b7 no paid staff';box.appendChild(s);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();
})();
