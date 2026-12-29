// Ekran yalnızca seçim ve metin gönderir. Gemini çağrıları app.py içinde yapılır.
export default function ({parentElement, data, setTriggerValue}) {
  const root=parentElement.querySelector('#interview');
  const $=s=>root.querySelector(s);
  const d=data;
  const ekran=root.durum ||= {sayfa:'ana',rol:0,seviye:0,cevap:'',surum:-1};
  const s=ekran;
  const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const yollar={
    home:'<path d="M5 5h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 3v-3a2 2 0 0 1-1-2V7a2 2 0 0 1 2-2Z"/><path d="M8 10h8M8 14h5"/>',
    history:'<path d="M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2"/>',
    help:'<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 5 2.2c-1.4 1.1-2 1.2-2 2.8m0 3h.01"/>',
    python:'<path fill="currentColor" stroke="none" d="M12 1C6.5 1 6 2.6 6 5v2h6v1H4C1.5 8 1 10.5 1 13s1.3 4.4 3.2 4.4H6v-2.6C6 12.1 7.6 11 10 11h4c2.1 0 3.6-1.4 3.6-3.4V4C17.6 1.9 15.7 1 12 1ZM8.9 3a1.05 1.05 0 1 1 0 2.1A1.05 1.05 0 0 1 8.9 3Z"/><path fill="currentColor" opacity=".78" stroke="none" transform="rotate(180 12 12)" d="M12 1C6.5 1 6 2.6 6 5v2h6v1H4C1.5 8 1 10.5 1 13s1.3 4.4 3.2 4.4H6v-2.6C6 12.1 7.6 11 10 11h4c2.1 0 3.6-1.4 3.6-3.4V4C17.6 1.9 15.7 1 12 1ZM8.9 3a1.05 1.05 0 1 1 0 2.1A1.05 1.05 0 0 1 8.9 3Z"/>',
    code:'<path d="m7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16"/>',
    server:'<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.01M7 17.5h.01M11 6.5h5M11 17.5h5"/>',
    chart:'<path d="M3 3v17h18M8 15v-4m5 4V5m5 10V8" stroke-width="2.2"/>',
    brain:'<path d="M12 5C11 1 5 2 6 6c-3 0-4 4-2 6-3 3 0 7 2 6 0 5 6 4 6 1V5Zm0 0c1-4 7-3 6 1 3 0 4 4 2 6 3 3 0 7-2 6 0 5-6 4-6 1M6 6q0 3 3 3m9-3q0 3-3 3M6 18q0-3 3-3m9 3q0-3-3-3M12 12h-2"/>',
    shield:'<path d="M12 2c3 2 6 3 8 3v7c0 5-5 9-8 10-3-1-8-5-8-10V5c2 0 5-1 8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    right:'<path d="M4 12h16m-7-7 7 7-7 7"/>',left:'<path d="M20 12H4m7-7-7 7 7 7"/>',
    tick:'<path d="m5 12 4 4L19 6" stroke-width="2.6"/>',
    cross:'<path d="m6 6 12 12M6 18 18 6"/>',
    play:'<circle cx="12" cy="12" r="9"/><path fill="currentColor" stroke="none" d="M10 8v8l6-4z"/>',
    lock:'<rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 1 1 8 0v3m-4 4v3"/>',
    bag:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V4h6v3M3 12q9 3 18 0M12 12v3"/>',
    grade:'<path d="M4 19v-4m5 4v-8m5 8V7m5 12V3" stroke-width="2.4"/>',
    notes:'<rect x="4" y="5" width="16" height="16" rx="2"/><rect x="8" y="3" width="8" height="4" rx="1"/><path d="m9 14 2 2 4-5"/>',
    bolt:'<path fill="currentColor" stroke="none" d="M12 1q1 10 11 11-10 1-11 11Q11 13 1 12 11 11 12 1Z"/>',
    trash:'<path d="M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7"/>',
  };
  const icon=(id,n=19)=>`<svg width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${yollar[id]}</svg>`;
  const but=(action,label,cl='link')=>`<button type="button" data-do="${action}" class="${cl}">${label}</button>`;
  const tipler=['python','code','server','chart','brain','shield'];
  const alt=['Python, veri yapıları','JavaScript, arayüz','API, veri tabanları','İstatistik, veri analizi','Modelleme, MLOps','Ağ, veri güvenliği'];
  const check=on=>`<span class="dot">${on?icon('tick',14):''}</span>`;
  const logo='<svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="brand" x1="0" y1="0" x2="1" y2=".8"><stop stop-color="#65cfff"/><stop offset=".54" stop-color="#657dff"/><stop offset="1" stop-color="#9664ff"/></linearGradient></defs><path fill="url(#brand)" d="M5 34V13C5 6 10 3 17 3H25C33 3 37 8 37 16V20C37 28 32 32 25 32H15L7 37Q5 38 5 34Z"/><path stroke="#fff" stroke-width="2.6" stroke-linecap="round" d="M12 16v4m5-8v12m5-15v17m5-13v9m5-6v3"/></svg>';
  const baslik=(title,desc)=>`<div class="hero"><canvas aria-hidden="true" class="dalga"></canvas><h1>${title}</h1><p>${desc}</p></div>`;
  const orb='<div class="space"><canvas class="orb" aria-hidden="true"></canvas></div>';
  const hata=()=> d.hata&&s.hata?`<p class="error" role="alert">${esc(d.hata)}</p>`:'';
  function ozet() {
    return `<div class="summary panel">${orb}<div class="details"><h2>Mülakat özeti</h2>
      <div class="row">${icon('bag',17)} Pozisyon <b>${esc(d.roller[s.rol])}</b></div>
      <div class="row">${icon('grade',17)} Seviye <b>${esc(d.seviyeler[s.seviye])}</b></div>
      <div class="row">${icon('notes',17)} Değerlendirme <b>4 kriter</b></div>
      ${hata()}${but('basla','Mülakatı başlat '+icon('right',20),'primary wide')}
      ${but('demo',icon('play',17)+' Örnek sonucu incele','demo link')}</div></div>`;
  }
  function ana(){
    const roller=d.roller.map((r,i)=>`<button type="button" data-do="rol${i}" aria-pressed="${i===s.rol}" class="card role r${i}">
      <span class="pic">${icon(tipler[i],26)}</span><span class="roletext"><strong>${esc(r)}</strong><small>${alt[i]}</small></span>${check(s.rol===i)}</button>`).join('');
    const seviyeler=d.seviyeler.map((l,i)=>`<button type="button" data-do="sev${i}" aria-pressed="${s.seviye===i}" class="card level">
      <span class="bars">${[0,1,2].map(j=>`<i class="${j<=i?'up':''}"></i>`).join('')}</span>${esc(l)}${check(s.seviye===i)}</button>`).join('');
    return baslik('Mülakatını hazırla','Pozisyonunu ve deneyim seviyeni seçerek teknik mülakat provana başla.')+
      `<div class="setup"><div class="choices">
      <h2 id="rol"><span class="step">1</span>Pozisyon seç</h2>
      <div class="roles" role="group" aria-labelledby="rol">${roller}</div>
      <h2 id="deneyim"><span class="step">2</span>Deneyim seviyesi</h2>
      <div class="levels" role="group" aria-labelledby="deneyim">${seviyeler}</div></div>
      ${ozet()}</div>`;
  }
  const tag=(rol,sev)=>`<div class="tag r${d.roller.indexOf(rol)}"><span class="pic">${icon(tipler[d.roller.indexOf(rol)],22)}</span><strong>${esc(rol)}</strong><span class="chip">${esc(sev)}</span></div>`;
  const soruMetni=metin=>{const a=metin.split(/(?:^|\s)(?:[1-4])\)\s*/);return a.length===5?`<p>${esc(a[0])}</p><ol>${a.slice(1).map(x=>'<li>'+esc(x)+'</li>').join('')}</ol>`:'<p>'+esc(metin)+'</p>'};
  const giris=(ek=false)=>`<div class="input"><label for="yanit">${ek?'Takip sorusuna cevabın':'Cevabın'}</label>
    <textarea id="yanit" maxlength="5000" rows="${ek?5:10}" placeholder="Açıklamanı veya kodunu buraya yaz…" spellcheck="false">${esc(s.cevap)}</textarea>
    <div class="count"><span>Ctrl + Enter ile gönder</span><span id="sayac">${s.cevap.length} / 5000</span></div>
    ${hata()}${but('gonder',(ek?'Takip cevabımı değerlendir':'Cevabımı değerlendir')+icon('right'),'primary wide')}</div>`;
  function soru() {
    return `<div class="bar">${tag(...d.secim)}${but('cik',icon('cross',17)+' Mülakatı bitir')}</div>
    <div class="work"><div class="panel box"><h2>${icon('home')} Mülakat sorusu</h2>${soruMetni(d.soru)}</div>
    <div class="panel box">${giris()}</div></div>`;
  }
  function puanKarti(a, baslik, demo){
    const x=a.sonuc;
    const notlar=x.olcutler.map((v,i)=>`<div class="kriter"><span class="not ${v.puan?'yes':'no'}">${icon(v.puan?'tick':'cross',16)}</span>
      <div><strong>${esc(a.olcutler[i])}</strong><p>${esc(v.gerekce)}</p></div><b>${Number(v.puan)}/1</b></div>`).join('');
    return `<section class="box panel"><div class="score"><div class="ring" style="--val:${Number(x.toplam_puan)*25}%"><span>${Number(x.toplam_puan)}<small>/4</small></span></div>
      <div><h2>${baslik}</h2><p>4 kriterden ${Number(x.toplam_puan)} tanesi karşılandı.</p></div></div>${notlar}
      <details ${demo?'open':''}><summary>Soru ve ${demo?'örnek cevap':'cevabın'}</summary>${soruMetni(a.soru)}<pre>${esc(a.cevap)}</pre></details></section>`;
  }
  function rapor(){
    const demo=s.sayfa==='demo', gecmis=s.sayfa==='detay';
    const a=demo?d.ornek:d.gecmis[gecmis?s.no:0];
    if (!a) return ana();
    const don=gecmis?'gecmis':demo?'ana':'bitir';
    let sag;
    if(a.takip){
      sag=puanKarti(a.takip,'Takip sorusu',demo);
    }else if(a.takip_sorusu){
      sag=`<section class="box panel follow"><h2>${icon('bolt')} Takip sorusu</h2>${soruMetni(a.takip_sorusu)}
        ${gecmis?'<small>Bu soru yanıtlanmadı.</small>':'<small>Bu soru kendi dört kriteriyle puanlanır. İlk puanın değişmez.</small>'+giris(true)}</section>`;
    }else{
      sag=`<section class="box panel follow"><h2>${icon('tick')} Mülakat tamamlandı</h2><p>Tüm kriterleri karşıladın. Tam puan aldığın için bu tur burada bitti.</p>
        ${gecmis?'':but('bitir','Yeni mülakat '+icon('right'),'primary wide')}</section>`;
    }
    return `<div class="bar">${tag(a.pozisyon,a.seviye)}${but(don,icon('left')+(gecmis?'Geçmişe dön':demo?'Geri dön':'Yeni mülakat'))}</div>
      ${demo?'<div class="info">Kayıtlı örnek · Gemini iki soruyu ayrı ayrı puanladı. Bu örneği incelemek kota kullanmaz.</div>':''}
      <div class="work ${a.takip?'':'result'}">${puanKarti(a,'İlk soru',demo)}${sag}</div>`;
  }
  function puanOzeti(r){
    return `<b>İlk ${Number(r.sonuc.toplam_puan)}/4${r.takip?'<br>Takip '+Number(r.takip.sonuc.toplam_puan)+'/4':''}</b>`;
  }
  function gecmis(){
    return baslik('Mülakat geçmişi','Bu oturumdaki son 10 provanı inceleyebilirsin. Sayfayı yenilediğinde geçmişin silinir.')+
    (d.gecmis.length?`<div class="stack">${d.gecmis.map((r,i)=>but('detay'+i,tag(r.pozisyon,r.seviye)+`<span class="brief">${esc(r.soru)}</span>${puanOzeti(r)}${icon('right')}`,'card entry')).join('')}
    ${but('sil',icon('trash')+' Geçmişi temizle')}</div>`:`<section class="panel empty">${icon('history',42)}<h2>Henüz bir mülakatın yok</h2><p>Tamamladığın mülakatların sonuçlarını burada göreceksin.</p>${but('ana','Mülakat hazırla '+icon('right'),'primary')}</section>`);
  }
  function dialog(kind){
    const yardim=kind==='yardim', sil=kind==='sil';
    const metin=yardim?`<h2>Nasıl çalışır?</h2><h3>1. Mülakatını hazırla</h3><p>Bir pozisyon ve seviye seç. Gemini bir teknik soru hazırlar, ardından soruyu ve dört puanlama ölçütünü kontrol eder.</p>
    <h3>2. Cevabını yaz</h3><p>Çözümünü anlat veya kodunu paylaş. Yanıtın değerlendirme için Gemini’ye gönderilir. Kişisel ya da gizli bilgi yazma.</p>
    <h3>3. Geri bildirim al</h3><p>Her kriter 1 puan. 4/4 alırsan mülakat biter. Eksik varsa bir takip sorusu gelir. Her soru kendi dört kriterine göre ayrı puanlanır. Yapay zekâ değerlendirmesi hata içerebilir.</p>`:
    `<h2>${sil?'Geçmiş temizlensin mi?':'Mülakatı bitir?'}</h2><p>${sil?'Bu oturumdaki tüm sonuçlar kaldırılacak.':'Göndermediğin cevabın silinecek.'}</p>`;
    const el=$('dialog');
    el.innerHTML=but('kapat',icon('cross'),'close link')+metin+(yardim?but('kapat','Anladım','primary wide'): `<div class="buttons">${but('kapat','Vazgeç')}${but(sil?'temizle':'bitir',sil?'Temizle':'Bitir','primary')}</div>`);
    el.querySelector('.close').setAttribute('aria-label','Kapat');
    el.showModal();
  }
  function draw(){
    clearTimeout(s.timer);
    const hist=['gecmis','detay'].includes(s.sayfa);
    root.innerHTML=`<header><div class="wrap top">
      ${but('ana',logo+'<span>Interview<em>AI</em></span>','brand')}
      <nav>${but('ana',icon('home',18)+'Mülakat','nav '+(hist?'':'active'))}${but('gecmis',icon('history',18)+'Geçmiş','nav '+(hist?'active':''))}</nav>
      ${but('yardim',icon('help',18)+'<span>Nasıl çalışır?</span>','help link')}</div></header>
      <main class="wrap">${s.sayfa==='soru'?soru():s.sayfa==='gecmis'?gecmis():['sonuc','demo','detay'].includes(s.sayfa)?rapor():ana()}</main>
      <footer class="wrap"><span>${icon('lock',15)} Yanıtların Gemini ile değerlendirilir. Kişisel bilgi paylaşma.</span><span class="powered">${icon('bolt',15)} Gemini 3.1 Flash-Lite</span></footer>
      <dialog aria-label="Bilgilendirme"></dialog>`;
    $('.help').setAttribute('aria-label','Nasıl çalışır?');
    ciz($('.dalga')); ciz($('.orb'));
    if($('#yanit')) $('#yanit').oninput=e=>{s.cevap=e.target.value;$('#sayac').textContent=s.cevap.length+' / 5000';$('button[data-do=gonder]').disabled=!s.cevap.trim()};
    if($('#yanit')) $('#yanit').oninput({target:$('#yanit')});
  }
  function send(olay) {
    if(s.busy) return;
    s.busy=true;
    if($('dialog').open)$('dialog').close();
    const bas=olay.tip==='basla';
    $('main').innerHTML=`<div class="waiting" role="status">${orb}<h2>${bas?'Mülakat sorusu hazırlanıyor…':['cevap','takip'].includes(olay.tip)?'Cevabın değerlendiriliyor…':'Bir saniye…'}</h2><p id="wait">${bas?'Gemini soruyu ve değerlendirme kriterlerini kontrol edecek.':'Lütfen bu sayfayı açık tut.'}</p></div>`;
    root.scrollIntoView({block:'start'});
    ciz($('.orb'));
    s.timer=setTimeout(()=>{if($('#wait'))$('#wait').textContent='İşlem biraz uzadı. İsteğin hâlâ devam ediyor.'},18000);
    setTriggerValue('olay',olay);
  }
  root.onclick=e=>{
    const btn=e.target.closest('button[data-do]');
    if(!btn||s.busy)return;
    const a=btn.dataset.do;
    if(a==='kapat')return $('dialog').close();
    if(['yardim','sil','cik'].includes(a))return dialog(a);
    if(a==='gonder'&&s.cevap.trim())return send({tip:s.sayfa==='sonuc'?'takip':'cevap',metin:s.cevap});
    if(a==='basla')return send({tip:'basla',pozisyon:d.roller[s.rol],seviye:d.seviyeler[s.seviye]});
    if(a==='bitir'||a==='temizle')return send({tip:a});
    if(s.sayfa==='soru')return dialog('cik');
    s.hata=false;
    if(a.startsWith('rol')||a.startsWith('sev')){
      if(a.startsWith('rol'))s.rol=Number(a.slice(3));else s.seviye=Number(a.slice(3));
      draw();$('button[data-do='+a+']').focus({preventScroll:true});return;
    }
    if(a.startsWith('detay')){s.no=Number(a.slice(5));s.sayfa='detay';}
    else s.sayfa=a;
    draw();
    root.scrollIntoView({block:'start'});
  };
  root.onkeydown=e=>{if(e.target.id==='yanit'&&(e.metaKey||e.ctrlKey)&&e.key==='Enter')$('button[data-do=gonder]').click()};
  if(s.surum!==d.surum) {
    s.surum=d.surum;s.busy=false;s.hata=!!d.hata;
    if(!d.hata){s.sayfa=d.ekran;s.cevap='';}
    if(d.secim.length&&!d.hata){s.rol=d.roller.indexOf(d.secim[0]);s.seviye=d.seviyeler.indexOf(d.secim[1]);}
    draw();
    if(d.surum>0)root.scrollIntoView({block:'start'});
  }
}
