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
  var T=function(k,d){var v=box.getAttribute('data-t-'+k);return v||d;};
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
        line.textContent=T('sum',ar?'تقييم اللاعبين: {avg} من ٥ — {n} تقييم':'Players: {avg} of 5 — {n} ratings').replace('{avg}',avg).replace('{n}',n);
        if(show){
          var full=Math.round(d.avg), s='';
          for(var i=1;i<=5;i++) s+='<span class="'+(i<=full?'':'off')+'">★</span>';
          show.innerHTML=s; show.hidden=false;
        }
      } else {
        line.textContent=T('none',ar?'لسه محدش قيّم اللعبة.':'Nobody has rated this game yet.');
        if(show){ show.innerHTML=''; show.hidden=true; }
      }
    }).catch(function(){});
  }
  send.addEventListener('click', function(){
    if(!picked){ msg.hidden=false; msg.textContent=T('pick',ar?'اختار عدد النجوم الأول.':'Pick a star rating first.'); return; }
    send.disabled=true;
    fetch(API+'/?game='+slug,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({stars:picked,text:text.value})})
      .then(function(r){return r.json()}).then(function(d){
        msg.hidden=false;
        if(d&&d.ok){ msg.textContent=T('ok',ar?'شكرًا — التقييم اتسجل.':'Thanks — your rating is in.'); text.value=''; load(); }
        else { msg.textContent=T('err',ar?'مقدرناش نسجل التقييم دلوقتي. جرّب بعد شوية.':'Could not save the rating. Try again in a bit.'); send.disabled=false; }
      }).catch(function(){ msg.hidden=false; msg.textContent=T('off',ar?'مفيش اتصال. جرّب تاني.':'No connection. Try again.'); send.disabled=false; });
  });
  load();
})();

/* أوفلاين خفيف — بس على https، وبنسخة الأصول الحالية */
(function(){
  if(!('serviceWorker' in navigator) || location.protocol!=='https:'&&location.hostname!=='127.0.0.1'&&location.hostname!=='localhost') return;
  var me=document.currentScript && document.currentScript.src;
  if(!me) return;
  var sw=me.replace(/assets\/app-[a-f0-9]+\.js/, 'sw.js');
  navigator.serviceWorker.register(sw,{scope:sw.replace(/sw\.js$/,'')}).catch(function(){});
})();

/* حساب المطور — الـWorker بتاع الحسابات. النقاط حبر على ورق جوّه المتجر. */
(function(){
  var root=document.getElementById('dev'); if(!root) return;
  var API='https://dokkan-dev.becky-assistant.workers.dev';
  var KEY='dokkan_dev', ar=document.documentElement.lang==='ar';
  var tok=localStorage.getItem(KEY)||'';
  var mode='login';
  var auth=document.getElementById('dev-auth'), panel=document.getElementById('dev-panel');
  var msg=document.getElementById('d-msg');
  function say(el,txt){ if(!el) return; el.hidden=!txt; el.textContent=txt||''; }
  function api(path,opt){
    opt=opt||{};
    opt.headers=Object.assign({'Content-Type':'application/json'},opt.headers||{},tok?{'Authorization':'Bearer '+tok}:{});
    return fetch(API+path,opt).then(function(r){return r.json().then(function(j){ j.__status=r.status; return j; })});
  }
  [].forEach.call(root.querySelectorAll('.tab'),function(t){
    t.addEventListener('click',function(){
      mode=t.getAttribute('data-m');
      [].forEach.call(root.querySelectorAll('.tab'),function(x){x.classList.toggle('on',x===t)});
      document.getElementById('f-name').hidden=(mode!=='reg');
      document.getElementById('d-pass').setAttribute('autocomplete',mode==='reg'?'new-password':'current-password');
    });
  });
  document.getElementById('d-go').addEventListener('click',function(){
    var name=(document.getElementById('d-name').value||'').trim();
    var email=(document.getElementById('d-email').value||'').trim();
    var pw=document.getElementById('d-pass').value||'';
    say(msg,'');
    var body = mode==='reg' ? {name:name,email:email,pass:pw} : {email:email,pass:pw};
    api(mode==='reg'?'/register':'/login',{method:'POST',body:JSON.stringify(body)}).then(function(d){
      if(d && d.ok){ tok=d.token; localStorage.setItem(KEY,tok); load(); return; }
      var map={taken:ar?'البريد ده متسجل قبل كده.':'That email already has an account.',
               email:ar?'البريد مش صحيح.':'That email looks wrong.',
               pw:ar?'كلمة السر قصيرة — ٨ حروف على الأقل.':'Password too short — 8 characters at least.',
               name:ar?'الاسم قصير.':'Name too short.',
               bad:ar?'البريد أو كلمة السر غلط.':'Wrong email or password.'};
      say(msg,map[d&&d.error]||(ar?'حصلت مشكلة. جرّب تاني.':'Something went wrong. Try again.'));
    }).catch(function(){ say(msg,ar?'مفيش اتصال.':'No connection.'); });
  });
  function load(){
    if(!tok){ auth.hidden=false; panel.hidden=true; return; }
    api('/me').then(function(d){
      if(!d || d.__status===401){ tok=''; localStorage.removeItem(KEY); auth.hidden=false; panel.hidden=true; return; }
      auth.hidden=true; panel.hidden=false;
      document.getElementById('d-hello').textContent=d.name;
      document.getElementById('d-points').textContent=ar?String(d.points).replace(/[0-9]/g,function(x){return '٠١٢٣٤٥٦٧٨٩'[+x]}):d.points;
      document.getElementById('d-slots').textContent=ar?String(d.slots).replace(/[0-9]/g,function(x){return '٠١٢٣٤٥٦٧٨٩'[+x]}):d.slots;
      if(d.prices){ document.getElementById('p-slot').textContent=d.prices.slot; document.getElementById('p-feat').textContent=d.prices.feature; }
      var ul=document.getElementById('d-subs');
      ul.innerHTML = (d.subs&&d.subs.length) ? d.subs.map(function(s){
        var st={pending:ar?'قيد المراجعة':'In review',approved:ar?'منشورة':'Published',rejected:ar?'مرفوضة':'Declined'}[s.status]||s.status;
        return '<li><b>'+s.title+'</b> <span class="chip">'+st+'</span> <span class="dim">'+s.at+'</span></li>';
      }).join('') : '<li class="none">'+(ar?'مفيش تقديمات لسه.':'No submissions yet.')+'</li>';
      var lg=document.getElementById('d-ledger');
      lg.innerHTML=(d.ledger&&d.ledger.length)? d.ledger.map(function(x){
        return '<li><b>'+(x.d>0?'+':'')+x.d+'</b> '+x.why+' <span class="dim">'+x.at+'</span></li>';
      }).join('') : '<li class="none">'+(ar?'مفيش حركة نقاط لسه.':'No points activity yet.')+'</li>';
    }).catch(function(){});
  }
  document.getElementById('d-out').addEventListener('click',function(){
    tok=''; localStorage.removeItem(KEY); load();
  });
  [].forEach.call(root.querySelectorAll('[data-buy]'),function(btn){
    if(btn.disabled) return;
    btn.addEventListener('click',function(){
      var item=btn.getAttribute('data-buy'), m=document.getElementById('d-spendmsg');
      api('/spend',{method:'POST',body:JSON.stringify({item:item})}).then(function(d){
        if(d&&d.ok){ say(m,ar?'تم. اتخصم من نقاطك.':'Done. Points deducted.'); load(); }
        else if(d&&d.error==='points'){ say(m,ar?'النقاط مش كفاية.':'Not enough points.'); }
        else if(d&&d.error==='game'){ say(m,ar?'اختار لعبة الأول.':'Pick a game first.'); }
        else { say(m,ar?'مش عارف أصرف دلوقتي.':'Could not spend right now.'); }
      }).catch(function(){ say(m,ar?'مفيش اتصال.':'No connection.'); });
    });
  });
  load();
})();

/* فورم التقديم */
(function(){
  var f=document.getElementById('subform'); if(!f) return;
  var API='https://dokkan-dev.becky-assistant.workers.dev';
  var KEY='dokkan_dev', ar=document.documentElement.lang==='ar';
  var m=document.getElementById('s-msg');
  function say(t){ m.hidden=!t; m.textContent=t||''; }
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var tok=localStorage.getItem(KEY)||'';
    if(!tok){ say(ar?'لازم حساب مطوّر الأول — افتح حساب من صفحة «حساب المطور».':'You need a developer account first — create one on the developer page.'); return; }
    var body={title:document.getElementById('s-title').value.trim(),
              url:document.getElementById('s-url').value.trim(),
              desc:document.getElementById('s-desc').value.trim(),
              cat:document.getElementById('s-cat').value,
              rights:document.getElementById('s-rights').checked};
    say(ar?'بيبعت…':'Sending…');
    fetch(API+'/submit',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+tok},body:JSON.stringify(body)})
      .then(function(r){return r.json()}).then(function(d){
        if(d&&d.ok){ say(ar?'وصلت. هتراجعها وأرد عليك. النقاط: +'+d.note:'Sent. I will review it and get back to you. Points: +'+d.note); f.reset(); }
        else if(d&&d.error==='full'){ say(ar?'عندك تقديمات مفتوحة كتير — استنى المراجعة أو افتح فتحة إضافية بنقاطك.':'You have too many open submissions — wait for review or unlock an extra slot with points.'); }
        else if(d&&d.error==='auth'){ say(ar?'الحساب مش متعرف — سجّل دخول تاني.':'Session expired — sign in again.'); }
        else if(d&&d.error==='rights'){ say(ar?'لازم تأكد إن الحقوق حقّك.':'Please confirm the rights.'); }
        else { say(ar?'مش عارف أبعت دلوقتي. جرّب تاني.':'Could not send right now. Try again.'); }
      }).catch(function(){ say(ar?'مفيش اتصال.':'No connection.'); });
  });
})();

/* مراجعة التقديمات — بمفتاح الإدارة */
(function(){
  var root=document.getElementById('admin'); if(!root) return;
  var API='https://dokkan-dev.becky-assistant.workers.dev';
  var ar=document.documentElement.lang==='ar';
  var key=sessionStorage.getItem('dokkan_admin')||'';
  var msg=document.getElementById('a-msg');
  function say(t){ msg.hidden=!t; msg.textContent=t||''; }
  function esc(s){ return String(s||'').replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function render(list, el, decided){
    el.innerHTML = list.length ? list.map(function(s){
      var acts = decided ? '' :
        '<span class="admacts"><button type="button" class="btn s" data-ok="'+s.id+'">'+(ar?'موافقة':'Approve')+'</button>'+
        '<button type="button" class="btn s" data-no="'+s.id+'">'+(ar?'رفض':'Reject')+'</button></span>';
      var why = s.reason ? ' <span class="dim">'+(ar?'سبب: ':'Reason: ')+esc(s.reason)+'</span>' : '';
      return '<li><b>'+esc(s.title)+'</b> <span class="dim">'+esc(s.dev)+' · '+esc(s.at)+'</span>'+
             '<div class="admrow"><a href="'+esc(s.url)+'" target="_blank" rel="noopener">'+esc(s.url)+'</a></div>'+
             '<div class="admrow dim">'+esc(s.desc)+'</div>'+why+acts+'</li>';
    }).join('') : '<li class="none">'+(ar?'مفيش تقديمات في الانتظار.':'Nothing waiting.')+'</li>';
  }
  function load(){
    if(!key){ say(ar?'محتاج مفتاح الإدارة.':'Admin key needed.'); return; }
    fetch(API+'/admin/queue',{headers:{'X-Admin-Key':key}}).then(function(r){return r.json()}).then(function(d){
      if(d && d.error==='auth'){ say(ar?'المفتاح غلط.':'Wrong key.'); return; }
      say('');
      render(d.pending||[], document.getElementById('a-pending'), false);
      render(d.done||[], document.getElementById('a-done'), true);
    }).catch(function(){ say(ar?'مفيش اتصال.':'No connection.'); });
  }
  function decide(id, status, reason){
    fetch(API+'/admin/approve',{method:'POST',headers:{'Content-Type':'application/json','X-Admin-Key':key},
      body:JSON.stringify({id:id,status:status,reason:reason||''})})
      .then(function(r){return r.json()}).then(function(d){
        if(d&&d.ok){ say(status==='approved'?(ar?'اتوافقت. هتظهر في البيلد الجاي.':'Approved. It appears on the next build.'):(ar?'اترفضت.':'Rejected.')); load(); }
        else say(ar?'مش عارف أحفظ.':'Could not save.');
      }).catch(function(){ say(ar?'مفيش اتصال.':'No connection.'); });
  }
  root.addEventListener('click', function(e){
    var t=e.target;
    if(t.getAttribute && t.getAttribute('data-ok')) decide(t.getAttribute('data-ok'),'approved','');
    if(t.getAttribute && t.getAttribute('data-no')){
      var r=prompt(ar?'سبب الرفض (بيتبعت للمطور):':'Reason for rejection (shown to the developer):');
      if(r) decide(t.getAttribute('data-no'),'rejected',r);
    }
  });
  document.getElementById('a-go').addEventListener('click', function(){
    key=(document.getElementById('a-key').value||'').trim();
    sessionStorage.setItem('dokkan_admin', key);
    load();
  });
  if(key){ load(); }
})();

/* أوفلاين: تنزيل الحزمة بطلب من المستخدم */
(function () {
  var a = document.getElementById('offline');
  if (!a || !('serviceWorker' in navigator)) return;
  var L = (document.documentElement.lang || 'ar').slice(0, 2);
  var T = {
    ar: ['بننزّل ', 'متاح أوفلاين — تقدر تقفل النت وتلعب ✓', 'امسح الحزمة لتوفير المساحة', 'اتمسحت — المساحة اتحررت', 'مش متاح دلوقتي'],
    en: ['Downloading ', 'Available offline — turn off the internet and play ✓', 'Delete the pack to free space', 'Deleted — space freed', 'Not available right now'],
    zh: ['正在下载 ', '可离线使用 — 可以关掉网络直接玩 ✓', '删除离线包以释放空间', '已删除，空间已释放', '暂时不可用'],
    ru: ['Загрузка ', 'Доступно офлайн — можно выключить интернет и играть ✓', 'Удалить пакет, чтобы освободить место', 'Удалено — место освобождено', 'Сейчас недоступно'],
    ja: ['ダウンロード中 ', 'オフラインで遊べます — 通信を切っても大丈夫 ✓', '容量を空けるためパックを削除', '削除しました', '今は利用できません']
  }[L];
  if (!T) return;
  var base = a.textContent, wipe = null, done = false, busy = false;

  function showDone() {
    done = true; busy = false;
    a.textContent = T[1];
    if (!wipe) {
      wipe = document.createElement('a');
      wipe.href = '#'; wipe.textContent = T[2];
      a.parentNode.insertBefore(wipe, a.nextSibling);
      wipe.addEventListener('click', function (e) {
        e.preventDefault();
        navigator.serviceWorker.ready.then(function (reg) {
          var sw = reg.active || reg.waiting;
          if (sw) sw.postMessage({ type: 'uncache' });
        });
      });
    }
  }
  function showIdle() {
    done = false; busy = false;
    a.textContent = base;
    if (wipe) { wipe.parentNode.removeChild(wipe); wipe = null; }
  }
  function ask() {
    navigator.serviceWorker.ready.then(function (reg) {
      var sw = reg.active || reg.waiting || reg.installing;
      if (sw) sw.postMessage({ type: 'packstate' });
    }).catch(function () {});
  }
  a.addEventListener('click', function (e) {
    e.preventDefault();
    if (busy || done) return;
    busy = true; a.textContent = T[0] + '…';
    navigator.serviceWorker.ready.then(function (reg) {
      var sw = reg.active || reg.waiting || reg.installing;
      if (!sw) { busy = false; a.textContent = T[4]; return; }
      sw.postMessage({ type: 'precache' });
    }).catch(function () { busy = false; a.textContent = T[4]; });
  });
  navigator.serviceWorker.addEventListener('message', function (e) {
    var d = e.data || {};
    if (d.type === 'precache-progress' && d.total && busy) {
      a.textContent = T[0] + Math.round(d.done / d.total * 100) + '%';
    } else if (d.type === 'precache-done') {
      showDone();
    } else if (d.type === 'packstate') {
      if (d.have >= d.total - 1) showDone();
    } else if (d.type === 'uncache-done') {
      showIdle();
      a.textContent = T[3];
      setTimeout(function () { a.textContent = base; }, 4000);
    }
  });
  if (navigator.serviceWorker.controller) ask();
  else navigator.serviceWorker.addEventListener('controllerchange', ask);
})();
