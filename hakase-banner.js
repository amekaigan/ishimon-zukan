// 告知バナーの「ひらめきシャワー」（ゲームの HiramekiShower と同じ動き：8つぶ・上から・消える位置だけランダム・速さはそろえる）
(function(){
  document.querySelectorAll('.hk-shower').forEach(function(box){
    var rgb=box.getAttribute('data-rgb')||'123,140,255';
    var H=(box.offsetHeight||160)+10, SPEED=Math.max(28,H/6);
    function roll(d){var r=Math.random()<0.5?1:0.6+Math.random()*0.15,h=Math.round(H*r);d.style.setProperty('--h',h+'px');d.style.left=(Math.random()*94)+'%';d.style.animationDuration=(h/SPEED)+'s';}
    for(var i=0;i<8;i++){var d=document.createElement('span');d.className='hk-dot';var sz=4+Math.random()*4;d.style.width=d.style.height=sz+'px';
      d.style.background='radial-gradient(circle,#fff 0 30%,rgba('+rgb+',.9) 45%,rgba('+rgb+',0) 70%)';roll(d);d.style.animationDelay=(Math.random()*5)+'s';
      d.addEventListener('animationiteration',function(){roll(this);});box.appendChild(d);}
    if('IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(e){box.classList.toggle('hk-paused',!e.isIntersecting);});}).observe(box);}
  });
})();
