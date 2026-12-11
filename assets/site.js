window.vsiFigError=function(img){if(img.dataset.fallback){img.src=img.dataset.fallback;img.dataset.fallback='';return;}var f=img.closest('figure');if(f)f.classList.add('is-empty');img.remove();};
(function(){
  var d=document; d.documentElement.classList.add('js');
  var btn=d.querySelector('.menu'), nav=d.getElementById('nav');
  if(btn&&nav){
    btn.addEventListener('click',function(){var o=btn.getAttribute('aria-expanded')!=='true';btn.setAttribute('aria-expanded',String(o));nav.classList.toggle('open',o);});
    nav.addEventListener('click',function(ev){if(ev.target.closest('a')){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');}});
  }
  // publications: category chips + search
  function initPubs(root){
    var q=root.querySelector('#pub-q'); if(!q&&!root.querySelector('.chip')) return;
    var chips=[].slice.call(root.querySelectorAll('.chip')), groups=[].slice.call(root.querySelectorAll('.pub-group'));
    var empty=root.querySelector('#pub-empty');
    var cat='';
    function apply(){
      var s=q?q.value.trim().toLowerCase():'', n=0;
      groups.forEach(function(g){
        var inCat=!cat||g.id===cat, k=0;
        [].forEach.call(g.querySelectorAll('.pub'),function(it){var ok=inCat&&(!s||it.dataset.search.indexOf(s)>-1);it.hidden=!ok;if(ok)k++;});
        g.hidden=k===0; n+=k;
      });
      empty.hidden=n>0;
    }
    chips.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.cat;chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===c));});apply();});});
    if(q) q.addEventListener('input',apply); apply();
  }
  initPubs(d);
  // single-file preview router
  if(window.VSI_PREVIEW){
    var views=[].slice.call(d.querySelectorAll('.view'));
    var ids={}; views.forEach(function(v){ids[v.dataset.view]=v;});
    function show(hash){
      var h=(hash||'').replace('#','')||'top', target=d.getElementById(h), view=null;
      if(ids[h]) view=ids[h]; else if(h==='top') view=ids.index; else if(target) view=target.closest('.view');
      if(!view) return false;
      views.forEach(function(v){v.hidden=v!==view;});
      var key=view.dataset.view;
      d.querySelectorAll('.nav a').forEach(function(a){if(a.dataset.nav===key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
      if(target&&!ids[h]&&h!=='top') target.scrollIntoView(); else window.scrollTo(0,0);
      return true;
    }
    d.addEventListener('click',function(ev){var a=ev.target.closest('a[href^="#"]');if(!a)return;var h=a.getAttribute('href');if(h==='#main')return;
      if(show(h)){ev.preventDefault();try{history.replaceState(null,'',h);}catch(e){}}});
    show(location.hash);
  }
})();
// touch screens: portraits turn from black and white to color while they sit in the middle of the screen; a tap also toggles color
(function(){
  var d=document, mq=window.matchMedia&&window.matchMedia('(hover: none), (pointer: coarse)');
  if(!mq||!mq.matches) return;
  var ps=[].slice.call(d.querySelectorAll('.portrait'));
  if(!ps.length) return;
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('on',e.isIntersecting);});},
      {rootMargin:'-30% 0px -30% 0px',threshold:0});
    ps.forEach(function(p){io.observe(p);});
  } else { ps.forEach(function(p){p.classList.add('on');}); }
  ps.forEach(function(p){p.addEventListener('click',function(){p.classList.toggle('on');});});
})();
// People: Professor and Lab Members tabs, chosen by the URL hash (#professor, #members, or any section inside one)
(function(){
  var d=document, panels=[].slice.call(d.querySelectorAll('[data-panel]')), tabs=[].slice.call(d.querySelectorAll('[data-tab]'));
  if(!panels.length) return;
  function pick(h){
    h=(h||'').replace('#','');
    for(var i=0;i<panels.length;i++){var p=panels[i];if(p.dataset.panel===h||(h&&p.querySelector('[id="'+h+'"]')))return p.dataset.panel;}
    return panels[0].dataset.panel;
  }
  function show(name){
    panels.forEach(function(p){p.hidden=p.dataset.panel!==name;});
    tabs.forEach(function(t){if(t.dataset.tab===name)t.setAttribute('aria-current','page');else t.removeAttribute('aria-current');});
  }
  tabs.forEach(function(t){t.addEventListener('click',function(ev){ev.preventDefault();show(t.dataset.tab);
    try{history.replaceState(null,'','#'+t.dataset.tab);}catch(e){}});});
  window.addEventListener('hashchange',function(){show(pick(location.hash));var h=location.hash.replace('#','');if(h==='professor'||h==='members')window.scrollTo(0,0);});
  show(pick(location.hash));
  var h=location.hash.replace('#','');
  if(h&&h!=='professor'&&h!=='members'){var el=d.getElementById(h);if(el)el.scrollIntoView();}
  else if(h) window.scrollTo(0,0);
})();
// Home banner: one direction at a time; turns on its own, pauses on hover or focus, swipes on touch.
// Only the Explore button leads away; the tabs and arrows move between directions.
(function(){
  var b=document.querySelector('.banner'); if(!b) return;
  var slides=[].slice.call(b.querySelectorAll('.slide')), tabs=[].slice.call(b.querySelectorAll('.btab'));
  var n=slides.length, i=0, dwell=7000, t=0, hold=false;
  var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  b.style.setProperty('--dwell',dwell+'ms');
  function media(k){return slides[k].querySelector('video');}
  function restartBar(){var bar=tabs[i].querySelector('i');bar.style.animation='none';void bar.offsetWidth;bar.style.animation='';}
  function go(k){
    var v=media(i); if(v) v.pause();
    slides[i].classList.remove('on'); slides[i].setAttribute('aria-hidden','true'); slides[i].querySelector('.slide-more').tabIndex=-1;
    tabs[i].classList.remove('on'); tabs[i].setAttribute('aria-pressed','false');
    i=(k+n)%n;
    slides[i].classList.add('on'); slides[i].removeAttribute('aria-hidden'); slides[i].querySelector('.slide-more').removeAttribute('tabindex');
    tabs[i].classList.add('on'); tabs[i].setAttribute('aria-pressed','true');
    v=media(i); if(v&&!still){v.preload='auto';v.play().catch(function(){});}
    restartBar(); schedule(); overlay(i);
  }
  function schedule(){clearTimeout(t); if(still||hold) return; t=setTimeout(function(){go(i+1);},dwell);}
  tabs.forEach(function(x,k){x.addEventListener('click',function(){go(k);});});
  b.querySelector('.b-prev').addEventListener('click',function(){go(i-1);});
  b.querySelector('.b-next').addEventListener('click',function(){go(i+1);});
  function pause(p){hold=p;b.classList.toggle('paused',p);if(p)clearTimeout(t);else schedule();}
  b.addEventListener('mouseenter',function(){pause(true);}); b.addEventListener('mouseleave',function(){pause(false);});
  b.addEventListener('focusin',function(){pause(true);}); b.addEventListener('focusout',function(){pause(false);});
  var x0=null;
  b.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});
  b.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(dx)>40)go(i+(dx<0?1:-1));});
  b.addEventListener('keydown',function(e){if(e.key==='ArrowRight')go(i+1);if(e.key==='ArrowLeft')go(i-1);});
  document.addEventListener('visibilitychange',function(){if(document.hidden)clearTimeout(t);else schedule();});
  // overlays: a typed question and answer; image patches pruned to those that carry the subject
  var otimers=[];
  function later(ms,fn){otimers.push(setTimeout(fn,ms));}
  // the full sentence is laid out from the start (unseen) so the panel keeps its final size while the text appears
  function type(el,text,at,speed){
    el.innerHTML='<span class="tw"></span><span class="tg"></span>';
    var tw=el.firstChild, tg=el.lastChild; tg.textContent=text;
    later(at,function(){el.classList.add('typing');});
    for(var c=1;c<=text.length;c++)(function(c){later(at+c*speed,function(){tw.textContent=text.slice(0,c);tg.textContent=text.slice(c);if(c===text.length)el.classList.remove('typing');});})(c);
    return at+text.length*speed;
  }
  function inside(px,py,poly){var r=false;for(var a=0,z=poly.length-1;a<poly.length;z=a++){var xa=poly[a][0],ya=poly[a][1],xz=poly[z][0],yz=poly[z][1];
    if(((ya>py)!==(yz>py))&&(px<(xz-xa)*(py-ya)/(yz-ya)+xa))r=!r;}return r;}
  function tokens(slide){
    var cv=slide.querySelector('.ov-tokens'); if(!cv) return;
    var img=cv.parentNode.querySelector('img');
    var draw=function(){
      var W=cv.parentNode.clientWidth,H=cv.parentNode.clientHeight,dpr=window.devicePixelRatio||1; if(!W) return;
      cv.width=W*dpr;cv.height=H*dpr;var g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);
      var poly=JSON.parse(cv.dataset.poly), cols=12, rows=16, cw=W/cols, ch=H/rows, cells=[];
      for(var r=0;r<rows;r++)for(var c=0;c<cols;c++){
        var hit=false;
        for(var s=0;s<9&&!hit;s++){hit=inside((c+(s%3)*.4+.1)/cols,(r+Math.floor(s/3)*.4+.1)/rows,poly);}
        cells.push({x:c*cw,y:r*ch,keep:hit});
      }
      var pruned=cells.filter(function(q){return !q.keep;}).sort(function(){return Math.random()-.5;});
      // a pruned patch fades back into the ground over a few frames rather than dropping out at once
      var t0=null, dur=2600, start=700;
      function frame(now){
        if(t0===null)t0=now; var t=now-t0-start, k=0;
        g.clearRect(0,0,W,H);
        pruned.forEach(function(q,j){var a=Math.max(0,Math.min(1,(t-j*(dur/pruned.length))/500));
          if(a>=1)k++; if(a>0){g.fillStyle='rgba(12,13,15,'+(a*.82).toFixed(3)+')';g.fillRect(q.x,q.y,cw,ch);}});
        g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=1;g.beginPath();
        for(var c=0;c<=cols;c++){var x=Math.round(c*cw)+.5;g.moveTo(x,0);g.lineTo(x,H);}
        for(var r=0;r<=rows;r++){var y=Math.round(r*ch)+.5;g.moveTo(0,y);g.lineTo(W,y);} g.stroke();
        if(t<dur+600&&slide.classList.contains('on'))later(16,function(){requestAnimationFrame(frame);});
      }
      if(still){t0=-1e9;frame(0);return;}
      requestAnimationFrame(frame);
    };
    if(img.complete&&img.naturalWidth)draw();else img.addEventListener('load',draw,{once:true});
  }
  function overlay(k){
    otimers.forEach(clearTimeout); otimers=[];
    var sl=slides[k], q=sl.querySelector('.ov-q'), a=sl.querySelector('.ov-a');
    var fr=[].slice.call(sl.querySelectorAll('.ov-frames figure'));
    fr.forEach(function(f){f.classList.toggle('lit',still);});
    if(q&&!still){var t2=type(q,q.dataset.t,500,34);
      fr.forEach(function(f,j){later(t2+300+j*650,function(){f.classList.add('lit');});});
      type(a,a.dataset.t,t2+300+fr.length*650+200,26);}
    tokens(sl);
  }
  var rz=0; window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){tokens(slides[i]);},200);});
  if(!still) b.classList.add('playing');
  var v=media(0); if(v&&!still) v.play().catch(function(){});
  schedule(); overlay(0);
})();
