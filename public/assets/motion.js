/* LKBA motion: header state, hero load sequence, image reveals, stacked site frames, cursor, quotes, copy */
(function(){
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hdr=document.querySelector('header');
  var dtop=document.body.classList.contains('dtop');
  var top=document.getElementById('film')||document.querySelector('.phero');
  function onScroll(){var lim=top?top.offsetTop+top.offsetHeight-90:innerHeight*.6;if(hdr)hdr.classList.toggle('solid',!dtop||scrollY>lim)}
  onScroll(); addEventListener('scroll',onScroll,{passive:true});

  /* hero headline: words rise from a mask, once */
  var hero=document.getElementById('hero');
  if(hero){
    var h=hero.querySelector('.hero-h');
    if(h){h.innerHTML=h.textContent.trim().split(/\s+/).map(function(w,i){return '<span class="w"><span style="transition-delay:'+(i*90)+'ms">'+w.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span></span>'}).join(' ');h.setAttribute('aria-label',h.textContent)}
    var go=function(){requestAnimationFrame(function(){hero.classList.add('go')})};
    (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(go);
    setTimeout(go,1200);
  }
  var ph=document.querySelector('.phero'); if(ph)requestAnimationFrame(function(){ph.classList.add('go')});

  /* image reveals */
  var rx=document.querySelectorAll('.rx');
  if(reduce)rx.forEach(function(e){e.classList.add('in')});
  else{
    var rxt=false,rxCheck=function(){rxt=false;var h=innerHeight;rx.forEach(function(e){if(!e.classList.contains('in')){var r=e.getBoundingClientRect();if(r.top<h*.92&&r.bottom>0)e.classList.add('in')}})};
    var rxReq=function(){if(!rxt){rxt=true;requestAnimationFrame(rxCheck)}};
    addEventListener('scroll',rxReq,{passive:true});addEventListener('resize',rxReq);addEventListener('load',rxCheck);rxCheck();
    setTimeout(rxCheck,600);
  }

  /* stacked browser frames: earlier frames recede as the next one arrives */
  var bws=[].slice.call(document.querySelectorAll('.bw'));
  if(bws.length&&!reduce){
    var tick=false;
    var upd=function(){tick=false;if(innerWidth<=900){bws.forEach(function(b){b.style.removeProperty('--s');b.style.removeProperty('--b')});return}
      for(var i=0;i<bws.length-1;i++){
        var nx=bws[i+1].getBoundingClientRect(), me=bws[i].getBoundingClientRect();
        var p=Math.min(Math.max(1-(nx.top-me.top)/Math.max(me.height,1),0),1);
        bws[i].style.setProperty('--s',(1-p*.07).toFixed(4));bws[i].style.setProperty('--b',(1-p*.45).toFixed(3));
      }};
    addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(upd)}},{passive:true});addEventListener('resize',upd);upd();
  }

  /* cursor */
  var cur=document.querySelector('.cursor');
  if(cur&&matchMedia('(hover:hover) and (pointer:fine)').matches&&!reduce){
    var lbl=cur.querySelector('span');lbl.textContent=(window.LKI18N||{}).view||'View';
    var x=0,y=0,cx=0,cy=0,run=false;
    var loop=function(){cx+=(x-cx)*.2;cy+=(y-cy)*.2;cur.style.transform='translate('+cx+'px,'+cy+'px)';if(Math.abs(x-cx)+Math.abs(y-cy)>.3)requestAnimationFrame(loop);else run=false};
    addEventListener('pointermove',function(e){x=e.clientX;y=e.clientY;if(!run){run=true;requestAnimationFrame(loop)}},{passive:true});
    document.querySelectorAll('[data-cursor]').forEach(function(el){
      el.addEventListener('pointerenter',function(){cur.classList.add('on')});
      el.addEventListener('pointerleave',function(){cur.classList.remove('on')});
    });
  }


  /* projects: two rows moving sideways with the vertical scroll (desktop) */
  var hs=document.querySelector('.hs');
  if(hs){
    var tr=hs.querySelector('.hs-track'),bar=hs.querySelector('.hs-bar');
    var desk=matchMedia('(min-width:760px)'),dist=0,tick=false;
    var upd=function(){
      tick=false;
      var r=hs.getBoundingClientRect(),p=dist?Math.min(1,Math.max(0,-r.top/dist)):0;
      if(dist)tr.style.transform='translate3d('+(-p*dist)+'px,0,0)';
      if(bar)bar.style.setProperty('--p',p.toFixed(4));
    };
    var size=function(){
      if(!desk.matches||reduce){hs.style.height='';tr.style.transform='';dist=0;return}
      dist=Math.max(0,tr.scrollWidth-innerWidth);
      hs.style.height=(innerHeight+dist)+'px';upd();
    };
    addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(upd)}},{passive:true});
    addEventListener('resize',size);desk.addEventListener('change',size);
    addEventListener('load',size);tr.querySelectorAll('img').forEach(function(im){im.addEventListener('load',size)});size();
    tr.addEventListener('scroll',function(){if(desk.matches||!bar)return;bar.style.setProperty('--p',(tr.scrollLeft/(tr.scrollWidth-tr.clientWidth)||0).toFixed(4))},{passive:true});
  }

  /* quote switcher */
  document.querySelectorAll('.qtabs').forEach(function(t){
    var bs=t.querySelectorAll('button');
    bs.forEach(function(b){b.addEventListener('click',function(){
      bs.forEach(function(o){var on=o===b;o.setAttribute('aria-pressed',on);var q=document.getElementById(o.dataset.q);q.hidden=!on;q.classList.toggle('on',on)});
    })});
  });

  /* copy email */
  document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
    var t=b.dataset.copy,o=b.textContent,done=function(){b.textContent=(window.LKI18N||{}).copied||'Copied';setTimeout(function(){b.textContent=o},1800)};
    try{navigator.clipboard.writeText(t).then(done,function(){sel()})}catch(e){sel()}
    function sel(){var s=b.parentNode.querySelector('.sel');if(s){var r=document.createRange();r.selectNodeContents(s);var w=getSelection();w.removeAllRanges();w.addRange(r)}}
  })});

  /* mobile menu: lock scroll while open */
  var bg=document.getElementById('burger');
  if(bg)bg.addEventListener('click',function(){document.documentElement.classList.toggle('lock',bg.getAttribute('aria-expanded')==='true')});
})();
