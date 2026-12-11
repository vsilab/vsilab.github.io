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
// Home: a photograph uncovered patch by patch while the confidence trace climbs to the answer threshold
(function(){
  var fig=document.querySelector('.evidence'); if(!fig) return;
  var conf=fig.dataset.conf.split(',').map(Number), thr=+fig.dataset.thr, W=+fig.dataset.w, H=+fig.dataset.h, xmax=+fig.dataset.xmax;
  var tiles=[].slice.call(fig.querySelectorAll('.ev-tile[data-step]')).sort(function(a,b){return a.dataset.step-b.dataset.step;});
  var trace=fig.querySelector('.trace'), dot=fig.querySelector('.dot'), count=fig.querySelector('.ev-n');
  var n=conf.length, timers=[], raf=0;
  function P(k){return [W*k/xmax, H*(1-(k?conf[k-1]:0))];}
  function pts(k){var a=['0,'+H];for(var i=1;i<=k;i++){var p=P(i-1),q=P(i);a.push(q[0]+','+p[1],q[0]+','+q[1]);}return a;}
  function draw(k,f){            // state after k observed patches; f in [0,1] eases the k-th step in
    var a=pts(k-1>0?k-1:0);
    if(k>0){var p=P(k-1),q=P(k),x=p[0]+(q[0]-p[0])*Math.min(1,f*2),y=p[1]+(q[1]-p[1])*Math.max(0,f*2-1);a.push(x+','+p[1]);a.push(x+','+y);dot.setAttribute('cx',x);dot.setAttribute('cy',y);}
    else{dot.setAttribute('cx',0);dot.setAttribute('cy',H);}
    trace.setAttribute('points',a.join(' '));
  }
  function state(k){tiles.forEach(function(t,i){t.classList.toggle('on',i<k);});count.textContent=k;fig.classList.toggle('done',k>=n&&conf[n-1]>=thr);}
  function final(){state(n);draw(n,1);}
  function stop(){timers.forEach(clearTimeout);timers=[];cancelAnimationFrame(raf);}
  function at(ms,fn){timers.push(setTimeout(fn,ms));}
  function step(k){state(k);var t0=performance.now();(function go(now){var f=Math.min(1,(now-t0)/420);draw(k,f);if(f<1)raf=requestAnimationFrame(go);})(t0);}
  function play(){
    stop();state(0);draw(0,1);
    var t=900, dt=720;
    for(var k=1;k<=n;k++)(function(k){at(t,function(){step(k);});t+=dt;})(k);
    at(t+3800,play);
  }
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce||!('IntersectionObserver' in window)){final();return;}
  final();
  new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)play();else{stop();final();}});},{threshold:.35}).observe(fig);
})();
