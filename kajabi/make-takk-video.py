from pathlib import Path
R1 = Path.home()/"maren-bw-2026-review/kajabi"
R2 = Path.home()/"maren-bw-2026-runde-2/kajabi"
reg = (R2/"registrering.html").read_text()
EXTRA = reg[reg.index("/* runde 2: same theme"):reg.index("</style>")]

def parts(name):
    s = (R1/name).read_text()
    css = s[s.index('<link rel="preconnect"'):s.index("</style>")]
    helpers = s[s.index("  // ---- base helpers"):s.index("  // ---- page ----")]
    return s, css, helpers

RELOAD = """  // Reload at the next state change (within a day), so an open tab follows the schedule. Never while a video plays.
  function nextReload(){
    if(preview)return;var n=STATES.filter(function(x){return x.from&&at(x.from)>now;})[0];if(!n||at(n.from)-now>864e5)return;
    setTimeout(function(){var v=root.querySelector('video');if(v&&!v.paused&&!v.ended)v.addEventListener('pause',function(){location.reload();},{once:true});else location.reload();},at(n.from)-now+1500);
  }
"""
GCAL = """  function cal(){ // Google Calendar link and an .ics file for the live session (12.00 to 12.45)
    var s=at('2026-12-08T12:00'),e=at('2026-12-08T12:45');function f(ms){return new Date(ms).toISOString().replace(/[-:]/g,'').slice(0,15)+'Z';}
    var t='Lunsjpause med Maren',d='Lenken til lunsjpausen ligger i e-posten fra Maren.';
    root.querySelectorAll('[data-gcal]').forEach(function(a){a.href='https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(t)+'&dates='+f(s)+'/'+f(e)+'&details='+encodeURIComponent(d)+'&ctz=Europe/Oslo';a.target='_blank';a.rel='noopener';});
    var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Det lille pusterommet//Lunsjpause//NO','BEGIN:VEVENT','UID:lunsjpause-2026-12-08@detlillepusterommet.no','DTSTAMP:'+f(Date.now()),'DTSTART:'+f(s),'DTEND:'+f(e),'SUMMARY:'+t,'DESCRIPTION:'+d,'END:VEVENT','END:VCALENDAR'].join(String.fromCharCode(13,10));
    root.querySelectorAll('[data-ics]').forEach(function(a){a.href='data:text/calendar;charset=utf-8,'+encodeURIComponent(ics);a.download='lunsjpause-med-maren.ics';});
  }
"""

# ---------------- TAKK ----------------
s, css, helpers = parts("takk.html")
takk_head = """<!--
  Det lille pusterommet · Lunsjpause med Maren (runde 2) · TAKK-SIDE /julevideo-takk (redirect target of the form «BW26 R2 Live»)
  Paste this whole block into ONE Kajabi "Custom Code" section (full width, top/bottom padding 0).
  All CSS is scoped under .bw. All times are Oslo time (Europe/Oslo). No forms on this page.

  STATES (switch by themselves, Oslo time):
    prelive  until Wed 9 Dec 11:59     live  12:00 to 12:44 («Bli med nå»)
    etter    12:45 to Thu 10 Dec 23:59 (links to the recording on the video page)     closed  from Fri 11 Dec
  CONFIG at the top of the <script>: the live link (fill in when the meeting exists) and the video page URL.
  Preview with ?state=prelive|live|etter|closed
-->
"""
takk_body = """
<div class="bw" data-bw-page="takk">
  <div class="page jul-night fx-lights">
    <div class="wrap">
      <div class="card rise jul-sprig">
        <div data-state-show="prelive">
          <p class="eyebrow">Du er påmeldt</p>
          <h1>Vi ses <em>tirsdag kl. 12.00</em></h1>
          <p class="lead">Lenken til lunsjpausen ligger i e-posten jeg nettopp sendte deg. Finner du den ikke, så sjekk Reklame eller Søppelpost.</p>
          <p class="fx-btns"><a class="btn navy" href="#" data-gcal>Legg i Google Kalender</a> <a class="btn ghost" href="#" data-ics>Apple og Outlook</a></p>
          <h2>Én ting før tirsdag</h2>
          <p>Skriv ned alt som står på juleplanene dine. Også det ingen har bedt deg om. Vi skal bruke lista i lunsjpausen.</p>
          <h3>Vil du ha en forsmak?</h3>
          <p>Se julevideoen min, 20 minutter. Du trenger ikke, men den er der hvis du vil.</p>
          <p><a class="btn ghost" href="#" data-link="video">Se julevideoen</a></p>
        </div>
        <div data-state-show="live" hidden>
          <p class="eyebrow">Lunsjpause med Maren</p>
          <h1>Vi er live <em>nå</em></h1>
          <p class="lead">Ta med lunsjen og lista di.</p>
          <p><a class="btn" href="#" data-link="live">Bli med nå</a></p>
        </div>
        <div data-state-show="etter" hidden>
          <p class="eyebrow">Lunsjpausen er over</p>
          <h1>Opptaket kommer i ettermiddag <em>og ligger ute til onsdag kl. 23.59</em></h1>
          <p class="lead">Du kan se hele lunsjpausen i opptaket, også spørsmålene.</p>
          <p><a class="btn" href="#" data-link="video">Se opptaket</a></p>
        </div>
        <div data-state-show="closed" hidden>
          <h1>Påmeldingen er stengt</h1>
          <p class="lead">Takk for at du var innom. Jeg ønsker deg en fredelig jul.</p>
        </div>
        <div class="bye">
          <img src="https://haphuongharley-wq.github.io/maren-bw-2026-review/pages/img/maren-portrett-128.jpg" alt="Maren Kvalvaag-Toven" width="64" height="64" loading="lazy">
          <div><p data-state-show="prelive">Vi snakkes tirsdag,</p><p class="sig">Klem fra Maren</p></div>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
(function(){
  // ---- CONFIG ----
  var CONFIG={
    live:'',                                                    // link to the live session (fill in)
    video:'https://www.detlillepusterommet.no/julevideo-se'     // full URL of the video page
  };
  // ----------------
  var PAGE='takk';
  var STATES=[
    {name:'prelive'},
    {name:'live',from:'2026-12-08T12:00'},
    {name:'etter',from:'2026-12-08T12:45'},
    {name:'closed',from:'2026-12-10T00:00'}
  ];
"""
takk_tail = """  // ---- page ----
""" + GCAL + RELOAD + """  if(/github\\.io|^file:/.test(location.href))CONFIG.video='video.html';
  var state=resolve(STATES);
  apply(state);
  root.querySelectorAll('[data-link]').forEach(function(a){a.href=CONFIG[a.getAttribute('data-link')]||'#';});
  cal();nextReload();
})();
</script>
"""
takk_css_extra = EXTRA + """.bw .fx-btns{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 28px}
.bw .page .card h3{margin-top:1.2em}
"""
(R2/"takk.html").write_text(takk_head + css + takk_css_extra + "</style>\n" + takk_body + helpers + takk_tail)

# ---------------- VIDEO ----------------
s, css, helpers = parts("video.html")
offer = s[s.index('    <div id="tilbud" data-gate>'):s.index('  <!-- BETWEEN the rounds -->')]
def rep(t, o, n):
    assert o in t, o[:60]; return t.replace(o, n)
offer = rep(offer, '<p class="lead">Romjula viser deg mønsteret. Fra stress til ro hjelper deg å endre det, i 12 uker, ut fra ditt eget Enneagram-mønster.</p>',
            '<p class="lead">Lista di ble kortere i dag. Men mønsteret som skrev den, kommer tilbake i januar. Fra stress til ro hjelper deg å endre det, i 12 uker, ut fra ditt eget Enneagram-mønster.</p>')
offer = rep(offer, '<span data-state-show="r1d1 r2d1">Dagens pris, stiger kl. 23.59</span><span data-state-show="r1d2 r2d2">Siste dag i denne runden · stenger kl. 23.59</span>',
            '<span data-state-show="live d1">Dagens pris, stiger kl. 23.59</span><span data-state-show="d2">Siste dag · stenger kl. 23.59</span>')
offer = rep(offer, '<p class="save">Du sparer <span data-price="save">6 993 kr</span></p>',
            '<p class="save">Du sparer <span data-price="save">6 993 kr</span></p>\n            <p class="tomorrow" data-state-show="live d1">I morgen er prisen 8 997 kr.</p>')
offer = rep(offer, '<span data-state-show="r1d1 r2d1">Dagens pris · stiger kl. 23.59</span><span data-state-show="r1d2 r2d2">Siste dag i denne runden · stenger kl. 23.59</span>',
            '<span data-state-show="live d1">Dagens pris · stiger kl. 23.59</span><span data-state-show="d2">Siste dag · stenger kl. 23.59</span>')
offer = rep(offer, '          </div>\n          <div class="card price jul-sprig">', '''            <p class="co-note" data-rec="wait" hidden>Opptaket av lunsjpausen kommer i ettermiddag.</p>
          </div>
          <div class="co-sum" data-co hidden>
            <h3>Dette får du</h3>
            <ul class="ticks">
              <li>12 uker med Stopp · Se · Velg, i ditt eget tempo</li>
              <li>Enneagramtest, som gir deg skreddersydde videoer og coaching gjennom programmet</li>
              <li>Eget fellesskap med de andre deltakerne</li>
              <li>Gruppecoaching med Maren hver måned</li>
              <li>Direktesending hver måned, med felles meditasjon</li>
              <li>Ennea, en AI-assistent som er der døgnet rundt</li>
              <li>Gave: Romjulskalenderen, 8 luker fra 25. desember til 1. januar</li>
            </ul>
          </div>
          <div class="card price jul-sprig">''')
offer = offer.replace('<section class="dark jul-night">', '<section class="dark jul-night fx-lights">').replace('<section class="dark final center jul-night">', '<section class="dark final center jul-night fx-lights">')
VSL_POSTER = "https://haphuongharley-wq.github.io/maren-bw-2026-review/pages/video/julevideo-2026-poster.jpg"
VSL_SRC = "https://haphuongharley-wq.github.io/maren-bw-2026-review/pages/video/julevideo-2026.mp4"
player = f'''<div class="player" data-kajabi-video style="aspect-ratio:1188/488">
          <video controls playsinline preload="none" poster="{VSL_POSTER}" aria-label="Video">
            <source src="{VSL_SRC}" type="video/mp4">
          </video>
        </div>'''
video_head = """<!--
  Det lille pusterommet · Lunsjpause med Maren (runde 2) · VIDEOSIDE OG TILBUD /julevideo-se
  Paste this whole block into ONE Kajabi "Custom Code" section (full width, top/bottom padding 0).
  All CSS is scoped under .bw. All times are Oslo time (Europe/Oslo). NO KAJABI FORM on this page.

  CONFIG (top of the <script>): checkout links per day (every buy button charges the price it shows),
  the live link, the julevideo (VSL) and the recording of the live session.
    day 1 = 7 997 kr / 3 × 2 797 kr (offers 2151521890, 2151521901; Edpay 11524, 11527)
    day 2 = 8 997 kr / 3 × 3 147 kr (offers 2151521903, 2151521946; Edpay 11525, 11528)
  STATES (switch by themselves, Oslo time):
    prelive  until Wed 9 Dec 11:59 (julevideo, countdown to the live, no prices)
    live     12:00 to 12:44 (live link, day 1 price)
    d1       12:45 to 23:59 (day 1 price)      d2  Thu 10 Dec (day 2 price)      closed  from Fri 11 Dec
  CHECKOUT VIEW: from 12:00 until the recording is uploaded, the page is a checkout: no video, title and
  «Dette får du» on the left, price card and buy buttons on the right («Opptaket kommer i ettermiddag» after the live).
  FULL VIEW: once the recording is there, the page is video first again (the recording, «Se tilbudet ↓», the whole offer).
  RECORDING: the native Kajabi Video section placed AFTER this code section. Maren uploads the video there in the
  page builder. While it is empty, it stays hidden on the live site. Once it holds a video, the script moves the player
  into the page and switches to the full view. (CONFIG.recording.src still works as a fallback for an .mp4 link.)
  Preview: ?state=prelive|live|d1|d1opptak|d2|d2opptak|closed (…opptak = with the recording; previews use the julevideo as stand-in).
-->
"""
video_body = f"""
<div class="bw" data-bw-page="video">
  <p class="live-bar" data-state-show="live" hidden>Vi er live nå. <a href="#" data-link="live">Bli med i lunsjpausen</a></p>

  <!-- BEFORE the live: julevideo, no prices -->
  <div data-state-show="prelive">
    <section class="vhero dark jul-night fx-lights">
      <div class="wrap">
        <div class="qa">
          <p><b>Lunsjpause med Maren</b> tirsdag kl. 12.00. 45 minutter live, gratis.</p>
          <a href="#" data-link="reg">Hold av lunsjpausen min</a>
        </div>
        <p class="fx-count center" data-countdown="live" aria-label="Tid til lunsjpausen">Vi starter om <span><b data-cd="d">0</b> dager</span><span><b data-cd="h">00</b> timer</span><span><b data-cd="m">00</b> min</span></p>
        <h1>Hvorfor jula tapper flinke piker for krefter, og hvordan du <em>tar romjula tilbake for deg selv</em></h1>
        {player}
        <p class="note">Juleprisen åpner i lunsjpausen.</p>
      </div>
    </section>
  </div>

  <!-- SALE: live, d1, d2. Video first, the offer below opens on «Se tilbudet ↓» -->
  <div data-state-show="live d1 d2" hidden>
    <p class="ribbon" data-state-show="d1">Julepris · bare i dag</p>
    <p class="ribbon last" data-state-show="d2">Siste dag · stenger kl. 23.59</p>
    <section class="vhero dark jul-night fx-lights" data-sale-hero>
      <div class="wrap">
        <div class="qa" data-state-show="live"><p>Vi er live nå, med Maren.</p><a href="#" data-link="live">Bli med nå</a></div>
        <div class="qa" data-rec="wait" hidden><p>Opptaket av lunsjpausen kommer i ettermiddag.</p></div>
        <h1 data-rec="vsl">Hvorfor jula tapper flinke piker for krefter, og hvordan du <em>tar romjula tilbake for deg selv</em></h1>
        <h1 data-rec="rec" hidden>Lunsjpause med Maren <em>· opptak</em></h1>
        {player.replace('data-kajabi-video', 'data-kajabi-video data-sale-video')}
        <p class="line" data-rec="rec" hidden><a href="#" data-vsl>Har du bare 20 minutter? Se julevideoen i stedet.</a></p>
        <a class="btn" href="#tilbud" data-reveal>Se tilbudet ↓</a>
      </div>
    </section>

{offer}
  <!-- CLOSED -->
  <section class="shut jul-night fx-lights" data-state-show="closed" hidden>
    <div class="wrap narrow center">
      <h1>Påmeldingen er stengt</h1>
      <p class="lead">Takk for at du var innom. Jeg ønsker deg en fredelig jul.</p>
      <p class="sig">Maren</p>
    </div>
  </section>

</div>

<script>
(function(){{
function run(){{ // runs once the page is parsed, so the native Kajabi sections below exist
  // ---- CONFIG ----
  var CONFIG={{
    // full/split: Kajabi offers BW 1 (2151521890, 2151521901) and BW 2 (2151521903, 2151521946)
    // vipps/klarna: Edpay one payment BW 1 = 11524, BW 2 = 11525; vippsSplit: Edpay 3 months BW1 = 11527, BW2 = 11528
    day1:{{price:'7 997 kr',save:'6 993 kr',split:'3 × 2 797 kr',total:'8 391 kr',
      full:'https://www.detlillepusterommet.no/offers/wzFdMxUb/checkout',splitUrl:'https://www.detlillepusterommet.no/offers/EC82HuoB/checkout',
      vipps:'https://app.edpay.no/offer/119/11524/vipps-mobilepay',klarna:'https://app.edpay.no/offer/119/11524/stripe-klarna',vippsSplit:'https://app.edpay.no/offer/119/11527/vipps-mobilepay'}},
    day2:{{price:'8 997 kr',save:'5 993 kr',split:'3 × 3 147 kr',total:'9 441 kr',
      full:'https://www.detlillepusterommet.no/offers/jSCKoWZ7/checkout',splitUrl:'https://www.detlillepusterommet.no/offers/coLwY8LX/checkout',
      vipps:'https://app.edpay.no/offer/119/11525/vipps-mobilepay',klarna:'https://app.edpay.no/offer/119/11525/stripe-klarna',vippsSplit:'https://app.edpay.no/offer/119/11528/vipps-mobilepay'}},
    live:'',                                                    // link to the live session (fill in)
    reg:'https://www.detlillepusterommet.no/julevideo',         // registration page
    vsl:{{src:'{VSL_SRC}',poster:'{VSL_POSTER}'}},
    recording:{{src:'',poster:''}}                              // the live recording: set src on Wed afternoon
  }};
  // ----------------
  var PAGE='video';
  var STATES=[
    {{name:'prelive'}},
    {{name:'live',from:'2026-12-08T12:00'}},
    {{name:'d1',from:'2026-12-08T12:45'}},
    {{name:'d2',from:'2026-12-09T00:00'}},
    {{name:'closed',from:'2026-12-10T00:00'}}
  ];
  var END={{live:'2026-12-08T23:59',d1:'2026-12-08T23:59',d2:'2026-12-09T23:59'}},KEY='bw26-r2-offer-seen';
"""
video_tail = """  // ---- page ----
""" + RELOAD + """  var am=/^(d1|d2)opptak$/.exec(preview||''),alias=!!am,state=alias?am[1]:resolve(STATES);
  apply(state);if(alias)root.setAttribute('data-state',preview);
  if(/github\\.io|^file:/.test(location.href))CONFIG.reg='registrering.html';
  root.querySelectorAll('[data-link]').forEach(function(a){a.href=CONFIG[a.getAttribute('data-link')]||'#';});
  countdowns({live:'2026-12-08T12:00',end:END[state]});nextReload();
  // Recording: the native Kajabi Video section after this code section. On the live site an empty one is hidden and a
  // filled one is moved into the page. In the Kajabi page builder (an iframe) it is left alone so Maren can upload.
  var kv=null,box=root.querySelector('[data-sale-video]'),v=box.querySelector('video');
  if(window.self===window.top)[].forEach.call(document.querySelectorAll('[data-nova-role="player-wrapper"]'),function(w){
    if(root.contains(w)||!(root.compareDocumentPosition(w)&4))return;
    var sec=w.closest('[data-section-id]')||w.closest('section');
    if(!kv&&w.querySelector('.wistia_embed,iframe,video')){kv=w.closest('[id^="block-"]')||w;box.style.aspectRatio='auto';box.appendChild(kv);}
    if(sec&&!sec.contains(root))sec.style.display='none';
  });
  var day={live:1,d1:1,d2:2}[state];
  if(!day)return;
  var P=CONFIG['day'+day];
  root.querySelectorAll('[data-price]').forEach(function(el){el.textContent=P[el.getAttribute('data-price')];});
  root.querySelectorAll('[data-buy]').forEach(function(a){var k=a.getAttribute('data-buy');a.href=P[k==='split'?'splitUrl':k];});

  var rec=kv||CONFIG.recording.src||(alias?CONFIG.vsl.src:'');
  function play(m){
    if(kv){kv.style.display=m==='rec'?'':'none';v.style.display=m==='rec'?'none':'';
      if(m==='rec')v.pause();else(window._wq=window._wq||[]).push({id:'_all',onReady:function(x){x.pause();}});}
    else{var src=m==='rec'?rec:CONFIG.vsl.src,poster=m==='rec'?(CONFIG.recording.poster||CONFIG.vsl.poster):CONFIG.vsl.poster;
    if(v.querySelector('source').src!==src){v.pause();v.querySelector('source').src=src;v.poster=poster;v.load();}}
    root.querySelectorAll('[data-rec]').forEach(function(el){var k=el.getAttribute('data-rec');el.hidden=k==='wait'?!(state==='d1'&&!rec):k!==m;});
  }
  play(state!=='live'&&rec?'rec':'vsl');
  root.querySelectorAll('[data-vsl]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();play('vsl');});});

  // Checkout view during the live and until the recording is there: no video, the offer open at once.
  var co=state==='live'||!rec,gate=root.querySelector('[data-gate]'),sticky=root.querySelector('[data-sticky]'),hero=root.querySelector('[data-sale-hero]');
  root.classList.toggle('co',co);
  root.querySelectorAll('[data-co]').forEach(function(el){el.hidden=!co;});
  if(co){hero.hidden=true;[].forEach.call(gate.children,function(x){if(x.id!=='bli-med'&&!x.querySelector('.quotes,.faq'))x.hidden=true;});hero=root.querySelector('#bli-med .card.price');}
  // Full view, video first: the offer opens on the button, on #tilbud, or if this browser opened it before.
  var calm=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function seen(){try{return localStorage.getItem(KEY)==='1';}catch(e){return false;}}
  function reveal(go){
    gate.hidden=false;root.classList.add('has-sticky');
    try{localStorage.setItem(KEY,'1');}catch(e){}
    if(go){var t=root.querySelector('#bli-med');t.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});t.querySelector('h2').focus({preventScroll:true});}
  }
  gate.hidden=true;
  if(location.hash==='#tilbud'||location.hash==='#bli-med')setTimeout(function(){reveal(true);},0);
  else if(co||(!preview&&seen()))reveal(false);
  root.querySelectorAll('[data-reveal]').forEach(function(a){
    a.addEventListener('click',function(e){e.preventDefault();reveal(true);history.replaceState(null,'',location.search+'#tilbud');});
  });
  window.addEventListener('hashchange',function(){if(location.hash==='#tilbud')reveal(true);});
  function bar(){sticky.classList.toggle('show',!gate.hidden&&hero.getBoundingClientRect().bottom<0);}
  window.addEventListener('scroll',bar,{passive:true});bar();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run);else run();
})();
</script>
"""
video_css_extra = EXTRA + """.bw .vhero .fx-count{justify-content:center;color:#c9d2e3;margin:0 0 18px}
.bw .price .tomorrow{margin:-4px 0 14px;font-size:.92rem;color:var(--slate)}
.bw .vhero .line{margin:18px 0 22px}
.bw .vhero .line a{color:var(--gold-l)}
.bw[data-bw-page="video"]:not([data-state]){visibility:hidden;min-height:100vh}
/* checkout view (.co): during the live and until the recording is uploaded */
.bw .co-note{display:inline-block;margin:6px 0 0;padding:10px 16px;border-radius:var(--r-md);background:var(--gold-xl);color:var(--deep);font-weight:600;font-size:.95rem}
.bw.co #bli-med{padding:clamp(36px,5vw,64px) 0 clamp(40px,5vw,72px)}
.bw.co #bli-med>.wrap{display:flex;flex-direction:column;gap:28px}
.bw.co #bli-med .narrow{max-width:none;margin:0;text-align:left}
.bw.co #bli-med .narrow .eyebrow::after{display:none}
.bw.co #bli-med .card.price{width:100%;margin:0 auto;order:1}
.bw.co #bli-med .co-sum{order:2}
.bw .co-sum h3{margin:0 0 16px}
.bw .co-sum .ticks{margin:0;padding:0;list-style:none}
@media(min-width:900px){
  .bw.co #bli-med>.wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,480px);grid-template-rows:auto 1fr;column-gap:56px;row-gap:24px;align-items:start}
  .bw.co #bli-med .narrow,.bw.co #bli-med .co-sum{grid-column:1}
  .bw.co #bli-med .card.price{grid-column:2;grid-row:1 / span 2;position:sticky;top:24px;margin:0}
}
"""
(R2/"video.html").write_text(video_head + css + video_css_extra + "</style>\n" + video_body + helpers + video_tail)
print("ok")
