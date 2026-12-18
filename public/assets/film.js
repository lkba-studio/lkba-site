/* LKBA scroll film: the page scroll scrubs a frame sequence drawn on a canvas */
(function(){
  var sec=document.getElementById('film'); if(!sec)return;
  var cv=document.getElementById('filmc'), ctx=cv.getContext('2d');
  var N=+sec.dataset.n, base=(Math.min(screen.width,screen.height)<=820&&sec.dataset.baseM)?sec.dataset.baseM:sec.dataset.base, imgs=new Array(N), ok=new Array(N);
  var caps=[].slice.call(sec.querySelectorAll('.fcap')), bar=sec.querySelector('.film-bar i'), hint=sec.querySelector('.film-hint');
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce){sec.classList.add('still');caps.forEach(function(c){c.classList.add('on')});return}
  function name(i){return base+'f'+('000'+i).slice(-4)+'.jpg'}
  function load(i){if(imgs[i])return;var im=new Image();im.decoding='async';im.onload=function(){ok[i]=1;if(i===Math.round(cur))draw(true)};im.src=name(i);imgs[i]=im}
  /* coarse pass first so any scroll position has a nearby frame, then fill in */
  var order=[],seen={};[16,8,4,2,1].forEach(function(st){for(var i=0;i<N;i+=st)if(!seen[i]){seen[i]=1;order.push(i)}});
  var q=0;(function pump(){for(var k=0;k<6&&q<order.length;k++)load(order[q++]);if(q<order.length)setTimeout(pump,40)})();
  function nearest(i){for(var d=0;d<N;d++){if(ok[i-d])return i-d;if(ok[i+d])return i+d}return -1}
  var W=0,H=0,dpr=1,blurOK='filter' in ctx;
  function size(){dpr=Math.min(devicePixelRatio||1,2);W=cv.clientWidth;H=cv.clientHeight;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);draw(true)}
  var last=-1;
  function draw(force){
    var i=nearest(Math.round(cur)); if(i<0)return; if(i===last&&!force)return; last=i;
    var im=imgs[i], iw=im.naturalWidth, ih=im.naturalHeight, cw=cv.width, ch=cv.height;
    var cover=Math.max(cw/iw,ch/ih), w, h;
    if(cw/ch<1.1){ /* portrait: keep the subject readable, fill the rest with a soft dark echo of the frame */
      ctx.fillStyle='#161515';ctx.fillRect(0,0,cw,ch);
      if(blurOK){ctx.filter='blur('+Math.round(28*dpr)+'px) brightness(.45)';w=iw*cover;h=ih*cover;ctx.drawImage(im,(cw-w)/2,(ch-h)/2,w,h);ctx.filter='none'}
      var s=Math.max(cw/iw,ch*.56/ih);w=iw*s;h=ih*s;ctx.drawImage(im,(cw-w)/2,ch*.4-h/2,w,h);
    }else{w=iw*cover;h=ih*cover;ctx.drawImage(im,(cw-w)/2,(ch-h)/2,w,h)}
    sec.classList.add('ready');
  }
  var target=0,cur=0;
  function prog(){var r=sec.getBoundingClientRect(),span=r.height-innerHeight;return Math.min(Math.max(-r.top/Math.max(span,1),0),1)}
  function ui(p){
    caps.forEach(function(c){var on=p>=+c.dataset.a&&p<+c.dataset.b;if(c.classList.contains('on')!==on)c.classList.toggle('on',on)});
    if(bar)bar.style.transform='scaleX('+p.toFixed(4)+')';
    if(hint)hint.style.opacity=p>.02?0:'';
  }
  var running=false;
  function tick(){
    cur+=(target-cur)*.18;
    if(Math.abs(target-cur)<.05)cur=target;
    draw(false);
    if(cur!==target)requestAnimationFrame(tick);else running=false;
  }
  function onScroll(){var p=prog();target=p*(N-1);ui(p);if(!running){running=true;requestAnimationFrame(tick)}}
  addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',size);
  size();onScroll();
})();
