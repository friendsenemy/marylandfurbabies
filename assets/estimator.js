/* Rough federal deduction estimator for a gift of long-term real estate. Illustration only; nothing is sent anywhere. */
(function(){
  var f=document.getElementById('est'); if(!f) return;
  function n(id){var v=parseFloat((document.getElementById(id).value||'').replace(/[^0-9.]/g,''));return isNaN(v)?0:v;}
  function $(x){return '$'+Math.round(x).toLocaleString('en-US');}
  function run(){
    var v=n('est-value'),b=n('est-basis'),agi=n('est-agi'),r=parseFloat(document.getElementById('est-rate').value),cg=parseFloat(document.getElementById('est-cg').value);
    var out=document.getElementById('est-out');
    if(!v||!agi){out.innerHTML='<p>Enter the property value and your income to see an estimate.</p>';return;}
    var cap=0.30*agi,floor=0.005*agi,used=Math.min(v,cap),thisYear=Math.max(0,used-floor),carry=Math.max(0,v-used);
    var saved=thisYear*Math.min(r,0.35),gain=Math.max(0,v-b)*cg;
    out.innerHTML='<ul><li><strong>Deductible this year:</strong> about '+$(thisYear)+' (30% of income is '+$(cap)+', less the 0.5% floor of '+$(floor)+')</li>'+
      '<li><strong>Carried to later years:</strong> about '+$(carry)+', usable over the next five years</li>'+
      '<li><strong>Federal income tax saved this year:</strong> about '+$(saved)+'</li>'+
      '<li><strong>Capital gains tax avoided by not selling:</strong> about '+$(gain)+'</li></ul>';
  }
  f.addEventListener('input',run); f.addEventListener('submit',function(e){e.preventDefault();run();}); run();
})();
