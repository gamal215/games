(function () {
  var q = document.getElementById('q'),
      grid = document.getElementById('grid'),
      chips = document.getElementById('chips'),
      sort = document.getElementById('sort'),
      empty = document.getElementById('empty');
  if (!grid) return;
  var cards = [].slice.call(grid.querySelectorAll('.card'));
  var cat = 'all';

  function norm(s) {
    return (s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g, '')   // تشكيل
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/گ/g, 'ك').replace(/پ/g, 'ب')
      .replace(/\s+/g, ' ')
      .replace(/(^|\s)ال(?=[^\s])/g, '$1');                          // «الصلاه» = «صلاه»
  }
  cards.forEach(function (c) {
    c._n = norm(c.getAttribute('data-name') + ' ' + c.getAttribute('data-tags'));
  });

  function apply() {
    var term = norm(q ? q.value.trim() : '');
    var shown = 0;
    cards.forEach(function (c) {
      var ok = (cat === 'all' || c.getAttribute('data-cat') === cat) &&
               (!term || c._n.indexOf(term) > -1);
      c.style.display = ok ? '' : 'none';
      if (ok) shown++;
    });
    if (empty) empty.hidden = shown > 0;
  }

  function resort() {
    var v = sort ? sort.value : 'new';
    var arr = cards.slice();
    arr.sort(function (a, b) {
      if (v === 'rating') return (+b.getAttribute('data-rating')) - (+a.getAttribute('data-rating'));
      if (v === 'name') return a.getAttribute('data-name').localeCompare(b.getAttribute('data-name'), 'ar');
      return (b.getAttribute('data-date') || '').localeCompare(a.getAttribute('data-date') || '');
    });
    arr.forEach(function (c) { grid.insertBefore(c, empty); });
  }

  if (q) q.addEventListener('input', apply);
  if (sort) sort.addEventListener('change', function () { resort(); apply(); });
  if (chips) chips.addEventListener('click', function (e) {
    var b = e.target.closest('.chip');
    if (!b) return;
    cat = b.getAttribute('data-cat');
    [].forEach.call(chips.querySelectorAll('.chip'), function (x) {
      x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
    });
    apply();
  });
  resort();
  apply();
})();

/* ميل بسيط مع الماوس — ١٢ سطر، بدون مكتبات */
if(matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference)').matches){
  document.querySelectorAll('.card').forEach(function(c){
    c.addEventListener('mousemove',function(e){
      var r=c.getBoundingClientRect();
      var x=(e.clientX-r.left)/r.width-0.5, y=(e.clientY-r.top)/r.height-0.5;
      c.style.setProperty('--ty',(x*6).toFixed(2)+'deg');
      c.style.setProperty('--tx',(-y*6).toFixed(2)+'deg');
    });
    c.addEventListener('mouseleave',function(){c.style.removeProperty('--tx');c.style.removeProperty('--ty')});
  });
}

/* كشف الجهاز الضعيف — حركة مقفولة */
try{
  var hc=navigator.hardwareConcurrency||4, dm=navigator.deviceMemory||4;
  if(hc<=4||dm<=3||matchMedia('(prefers-reduced-motion:reduce)').matches){
    document.documentElement.classList.add('lite');
  }
}catch(e){}

/* «العبتها قبل كده» — على الجهاز بس */
(function(){
  var KEY='dokkan_played';
  var played={};
  try{ played=JSON.parse(localStorage.getItem(KEY)||'{}')||{}; }catch(e){}
  var grid=document.getElementById('grid'); if(!grid) return;
  grid.querySelectorAll('.card').forEach(function(c){
    var m=(c.getAttribute('href')||'').match(/g\/([a-z0-9-]+)\.html/);
    if(!m) return;
    c.setAttribute('data-slug',m[1]);
    if(played[m[1]]) c.classList.add('played');
    c.addEventListener('click',function(){
      try{ played[m[1]]=Date.now(); localStorage.setItem(KEY,JSON.stringify(played)); }catch(e){}
    });
  });
})();

/* عدّاد اللعب — Worker بسيط، مفيش توكن ولا سر */
(function(){
  var API='https://dokkan-ratings.becky-assistant.workers.dev';
  var m=location.pathname.match(/g\/([a-z0-9-]+)\.html/);
  var slug=m&&m[1];
  var out=document.getElementById('plays');
  if(!slug) return;
  if(out){
    fetch(API+'/stats?game='+slug).then(function(r){return r.json()}).then(function(d){
      if(d&&d.plays>0){ out.hidden=false; out.textContent=(document.documentElement.lang==='ar'?'اتفتحت ':'Opened ')+d.plays+(document.documentElement.lang==='ar'?' مرة':' times'); }
    }).catch(function(){});
  }
  var sent=false;
  function ping(){
    if(sent) return; sent=true;
    try{ navigator.sendBeacon(API+'/play', new Blob([JSON.stringify({game:slug})],{type:'text/plain;charset=UTF-8'})); }catch(e){}
  }
  document.querySelectorAll('a.btn.p').forEach(function(a){
    a.addEventListener('pointerdown',ping);
    a.addEventListener('touchstart',ping,{passive:true});
    a.addEventListener('click',ping);
  });
})();

/* حائط الشرف — بيقرا النتايج من الـWorker ويملا الجدول */
(function(){
  var t=document.getElementById('wall'); if(!t) return;
  var API='https://dokkan-ratings.becky-assistant.workers.dev';
  var ar=document.documentElement.lang==='ar';
  fetch(API+'/wall').then(function(r){return r.json()}).then(function(d){
    var g=(d&&d.games)||{};
    [].forEach.call(t.querySelectorAll('tr[data-g]'),function(tr){
      var v=g[tr.getAttribute('data-g')];
      var sc=tr.querySelector('.sc'), ch=tr.querySelector('.chal');
      if(v&&v.best>0){
        sc.textContent=(ar?String(v.best).replace(/[0-9]/g,function(x){return '٠١٢٣٤٥٦٧٨٩'[+x]}):v.best);
        ch.hidden=false;
        var u=tr.getAttribute('data-url');
        ch.href=u+(u.indexOf('?')>-1?'&':'?')+'wall='+v.best;
      } else {
        sc.textContent='—';
        sc.className='sc none';
      }
    });
  }).catch(function(){});
})();

/* تقييم اللاعبين — بيقرا ويكتب على الـWorker. مفيش نجوم كدابة: بتظهر بس لو فيه تقييمات حقيقية. */
(function(){
  var box=document.querySelector('.rate'); if(!box) return;
  var API='https://dokkan-ratings.becky-assistant.workers.dev';
  var slug=box.getAttribute('data-g'), ar=document.documentElement.lang==='ar';
  var line=document.getElementById('rate-line'), stars=[].slice.call(box.querySelectorAll('.stars button'));
  var text=document.getElementById('rate-text'), send=document.getElementById('rate-send'), msg=document.getElementById('rate-msg');
  var picked=0, show=document.getElementById('stars-show');
  function paint(n){ stars.forEach(function(b){ b.classList.toggle('on', +b.getAttribute('data-s')<=n); }); }
  stars.forEach(function(b){
    b.addEventListener('click', function(){ picked=+b.getAttribute('data-s'); paint(picked); });
    b.addEventListener('mouseenter', function(){ paint(+b.getAttribute('data-s')); });
  });
  box.querySelector('.stars').addEventListener('mouseleave', function(){ paint(picked); });
  function load(){
    fetch(API+'/?game='+slug).then(function(r){return r.json()}).then(function(d){
      if(d&&d.count>0){
        var n=d.count, avg=(Math.round(d.avg*10)/10);
        if(ar){ n=String(n).replace(/[0-9]/g,function(x){return '٠١٢٣٤٥٦٧٨٩'[+x]});
                avg=String(avg).replace(/[0-9]/g,function(x){return '٠١٢٣٤٥٦٧٨٩'[+x]}).replace('.','٫'); }
        line.textContent=(ar?'تقييم اللاعبين: ':'Players: ')+avg+(ar?' من ٥ — ':' of 5 — ')+n+(ar?' تقييم':' ratings');
        if(show){
          var full=Math.round(d.avg), s='';
          for(var i=1;i<=5;i++) s+='<span class="'+(i<=full?'':'off')+'">★</span>';
          show.innerHTML=s; show.hidden=false;
        }
      } else {
        line.textContent=ar?'لسه محدش قيّم اللعبة.':'Nobody has rated this game yet.';
        if(show){ show.innerHTML=''; show.hidden=true; }
      }
    }).catch(function(){});
  }
  send.addEventListener('click', function(){
    if(!picked){ msg.hidden=false; msg.textContent=ar?'اختار عدد النجوم الأول.':'Pick a star rating first.'; return; }
    send.disabled=true;
    fetch(API+'/?game='+slug,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({stars:picked,text:text.value})})
      .then(function(r){return r.json()}).then(function(d){
        msg.hidden=false;
        if(d&&d.ok){ msg.textContent=ar?'شكرًا — التقييم اتسجل.':'Thanks — your rating is in.'; text.value=''; load(); }
        else { msg.textContent=ar?'مقدرناش نسجل التقييم دلوقتي. جرّب بعد شوية.':'Could not save the rating. Try again in a bit.'; send.disabled=false; }
      }).catch(function(){ msg.hidden=false; msg.textContent=ar?'مفيش اتصال. جرّب تاني.':'No connection. Try again.'; send.disabled=false; });
  });
  load();
})();

/* أوفلاين خفيف — بس على https، وبنسخة الأصول الحالية */
(function(){
  if(!('serviceWorker' in navigator) || location.protocol!=='https:') return;
  var me=document.currentScript && document.currentScript.src;
  if(!me) return;
  var sw=me.replace(/assets\/app-[a-f0-9]+\.js/, 'sw.js');
  navigator.serviceWorker.register(sw,{scope:sw.replace(/sw\.js$/,'')}).catch(function(){});
})();
