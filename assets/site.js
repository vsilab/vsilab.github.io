window.vsiFigError=function(img){if(!img.dataset.retried){img.dataset.retried='1';var u=img.src;setTimeout(function(){img.src=u+(u.indexOf('?')<0?'?':'&')+'r='+Date.now();},1200);return;}if(img.dataset.fallback){img.src=img.dataset.fallback;img.dataset.fallback='';return;}var f=img.closest('figure');if(f)f.classList.add('is-empty');img.remove();};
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
// People: Professor and Lab Members tabs, chosen by the URL hash (#professor, #members, or any section inside one)
(function(){
  var d=document, panels=[].slice.call(d.querySelectorAll('[data-panel]')), tabs=[].slice.call(d.querySelectorAll('[data-tab]'));
  if(!panels.length) return;
  function pick(h){
    h=(h||'').replace('#','');
    for(var i=0;i<panels.length;i++){var p=panels[i];if(p.dataset.panel===h||(h&&p.querySelector('[id="'+h+'"]')))return p.dataset.panel;}
    return panels[0].dataset.panel;
  }
  var calm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(name,fade){
    panels.forEach(function(p){var was=p.hidden;p.hidden=p.dataset.panel!==name;
      // a panel opened by its tab arrives with the site's short fade; nothing fades on first load
      if(fade&&was&&!p.hidden&&!calm&&p.animate)p.animate([{opacity:0},{opacity:1}],{duration:200,easing:'cubic-bezier(.22,1,.36,1)'});});
    // photos in a tab that was hidden start loading as soon as the tab is shown (some browsers wait otherwise)
    panels.forEach(function(p){if(!p.hidden)[].slice.call(p.querySelectorAll('img[loading=lazy]')).forEach(function(im){im.loading='eager';});});
    tabs.forEach(function(t){if(t.dataset.tab===name)t.setAttribute('aria-current','page');else t.removeAttribute('aria-current');});
  }
  tabs.forEach(function(t){t.addEventListener('click',function(ev){ev.preventDefault();show(t.dataset.tab,true);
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
  
  function media(k){return slides[k].querySelector('video');}
  // restart the progress line without forcing a synchronous layout
  function restartBar(){var tb=tabs[i];tb.style.setProperty('--dwell',dwellFor(i)+'ms');var bar=tb.querySelector('i');bar.style.animation='none';
    requestAnimationFrame(function(){requestAnimationFrame(function(){bar.style.animation='';});});}
  function go(k){
    k=(k+n)%n; if(k===i){schedule();return;}            // the current direction: nothing to change
    var v=media(i); if(v) v.pause();
    slides[i].classList.remove('on'); slides[i].setAttribute('aria-hidden','true'); slides[i].querySelector('.slide-more').tabIndex=-1;
    tabs[i].classList.remove('on'); tabs[i].setAttribute('aria-pressed','false');
    i=(k+n)%n; load(slides[i]);
    slides[i].classList.add('on'); slides[i].removeAttribute('aria-hidden'); slides[i].querySelector('.slide-more').removeAttribute('tabindex');
    tabs[i].classList.add('on'); tabs[i].setAttribute('aria-pressed','true');
    v=media(i); if(v&&!still){v.preload='auto';v.play().catch(function(){});}
    restartBar(); schedule(); overlay(i);
  }
  function schedule(){clearTimeout(t); if(hold) return; t=setTimeout(function(){go(i+1);},dwellFor(i));}
  function dwellFor(k){var sl=slides[k];return sl.querySelector('.ov-q')?10500:sl.querySelector('.ov-eff')?12500:sl.querySelector('.oct-svg')?10000:8000;}
  tabs.forEach(function(x,k){x.addEventListener('click',function(){go(k);});});
  b.querySelector('.b-prev').addEventListener('click',function(){go(i-1);});
  b.querySelector('.b-next').addEventListener('click',function(){go(i+1);});
  function pause(p){hold=p;b.classList.toggle('paused',p);if(p)clearTimeout(t);else{restartBar();schedule();}}
  // only keyboard focus holds a slide; a mouse resting on the banner or a clicked tab does not stop it turning
  b.addEventListener('focusin',function(e){var fv=false;try{fv=e.target.matches(':focus-visible');}catch(x){}if(fv)pause(true);});
  b.addEventListener('focusout',function(){if(hold)pause(false);});
  // a swipe turns the slide only when it is clearly sideways, so scrolling the page never does
  var x0=null,y0=0;
  b.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;y0=e.touches[0].clientY;},{passive:true});
  b.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;
    if(Math.abs(dx)>40&&Math.abs(dx)>1.5*Math.abs(dy))go(i+(dx<0?1:-1));},{passive:true});
  b.addEventListener('keydown',function(e){if(e.key==='ArrowRight')go(i+1);if(e.key==='ArrowLeft')go(i-1);});
  document.addEventListener('visibilitychange',function(){if(document.hidden)clearTimeout(t);else schedule();});
  // overlays: a typed question and answer; image patches pruned to those that carry the subject
  var otimers=[];
  function later(ms,fn){otimers.push(setTimeout(fn,ms));}
  // the full sentence is laid out from the start (unseen) so the panel keeps its final size while the text appears
  // the query and the response appear with a short fade, not letter by letter
  function reveal(el,at){
    el.classList.remove('in');
    later(at,function(){el.classList.add('in');});
    return at+700;
  }
  // distillation: the same logits through a softmax whose temperature rises from 1 to 4
  function distill(sl){
    var bs=[].slice.call(sl.querySelectorAll('.kd-b')); if(!bs.length) return;
    var tv=sl.querySelector('.kd-tv'), z=bs.map(function(b){return +b.dataset.z;});
    function set(T){var ex=z.map(function(v){return Math.exp(v/T);}),s=ex.reduce(function(a,b){return a+b;},0);
      bs.forEach(function(b,j){b.firstChild.style.height=(100*ex[j]/s/.9).toFixed(1)+'%';});
      if(tv)tv.textContent=T.toFixed(1);}
    set(still?4:1); if(still) return;
    var t0=null,start=7000,dur=3000;
    function f(now){if(t0===null)t0=now;var u=Math.max(0,Math.min(1,(now-t0-start)/dur));u=u*u*(3-2*u);set(1+3*u);
      if(u<1&&sl.classList.contains('on'))requestAnimationFrame(f);}
    requestAnimationFrame(f);
  }
  function overlay(k){
    otimers.forEach(clearTimeout); otimers=[];
    var sl=slides[k], q=sl.querySelector('.ov-q'), a=sl.querySelector('.ov-a');
    var fr=[].slice.call(sl.querySelectorAll('.ov-frames figure'));
    fr.forEach(function(f){f.classList.toggle('lit',still);});
    if(q){q.classList.toggle('in',still);a.classList.toggle('in',still);}
    if(q&&!still){var t2=reveal(q,400)+600;
      fr.forEach(function(f,j){later(t2+j*750,function(){f.classList.add('lit');});});
      reveal(a,t2+fr.length*750+300);}
    distill(sl); octLayers(sl); dvtClip(sl);
    // token pruning as a ViT-B/16 did it on this image (EViT-style): three steps, and within each step the patches
    // with the least class-token attention fade out first, so the cut happens gradually rather than all at once
    var tg=sl.querySelector('.tok-grid');
    if(tg){
      var cells=[].slice.call(tg.children), st=[].slice.call(sl.querySelectorAll('.tok-stage span')), T=[0,1200,3000,4800];
      var lit=function(k){st.forEach(function(s,j){s.classList.toggle('on',j===k);});};
      cells.forEach(function(c){c.style.transitionDelay='0s';c.classList.toggle('p',still&&+c.dataset.s>0);});
      lit(still?3:0);
      if(!still){
        cells.forEach(function(c){var s=+c.dataset.s; if(!s) return;
          later(T[s]+(+c.dataset.d)*1300,function(){c.classList.add('p');});});
        [1,2,3].forEach(function(k){later(T[k],function(){lit(k);});});
      }
    }
  }
  // ultrasound: the clip's embeddings arrive one after another, in time order, and stay
  function dvtClip(sl){
    var cs=[].slice.call(sl.querySelectorAll('.dvt-m b'));
    if(!cs.length) return;
    cs.forEach(function(c){c.classList.toggle('lit',still);});
    if(still) return;
    cs.forEach(function(c,j){later(700+j*480,function(){c.classList.add('lit');});});
  }
  // OCT: each annotated retinal layer is swept in over the scan in turn, and its name lights below
  function octLayers(sl){
    var ls=[].slice.call(sl.querySelectorAll('.oct-l')), ks=[].slice.call(sl.querySelectorAll('.oct-key span'));
    if(!ls.length) return;
    ls.concat(ks).forEach(function(x){x.classList.remove('lit');});
    if(still){if(ls[0])ls[0].classList.add('lit');if(ks[0])ks[0].classList.add('lit');}
    if(still) return;
    // one layer at a time: each is shown alone, then gives way to the next
    ls.forEach(function(l,j){later(600+j*1100,function(){
      ls.concat(ks).forEach(function(x){x.classList.remove('lit');});
      l.classList.add('lit');if(ks[j])ks[j].classList.add('lit');});});
  }
  // once the page has loaded, fetch the other directions' pictures quietly, so no slide ever arrives blank
  function load(sl){[].slice.call(sl.querySelectorAll('img')).forEach(function(im){im.loading='eager';});
    [].slice.call(sl.querySelectorAll('image[data-href]')).forEach(function(im){im.setAttribute('href',im.getAttribute('data-href'));im.removeAttribute('data-href');});
    var vv=sl.querySelector('video');if(vv&&!still&&vv.preload==='none')vv.preload='metadata';}
  function warm(){slides.forEach(function(sl,k){if(k)load(sl);});}
  if(document.readyState==='complete')setTimeout(warm,300);else window.addEventListener('load',function(){(window.requestIdleCallback||function(f){setTimeout(f,300);})(warm);},{once:true});
  if(!still) b.classList.add('playing');
  var v=media(0); if(v&&!still) v.play().catch(function(){});
  restartBar(); schedule(); overlay(0);
})();

// images that are still loading appear with a short fade instead of popping in
(function(){
  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  [].slice.call(document.querySelectorAll('main img')).forEach(function(im){
    if(im.complete||(im.closest('.banner')&&!im.closest('.slide.on'))) return;   // other slides' pictures are fetched ahead
    if(im.closest('.works')&&im.getAttribute('fetchpriority')==='high') return;   // the first Research picture comes with the page: no fade
    im.style.opacity='0'; im.style.transition='opacity .4s cubic-bezier(.22,1,.36,1)';
    var on=function(){im.style.opacity='';};
    im.addEventListener('load',on,{once:true}); im.addEventListener('error',on,{once:true});
  });
})();
