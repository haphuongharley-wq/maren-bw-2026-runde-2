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
    var s=at('2026-12-09T12:00'),e=at('2026-12-09T12:45');function f(ms){return new Date(ms).toISOString().replace(/[-:]/g,'').slice(0,15)+'Z';}
    var t='Lunsjpause med Maren',d='Lenken til lunsjpausen ligger i e-posten fra Maren.';
    root.querySelectorAll('[data-gcal]').forEach(function(a){a.href='https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(t)+'&dates='+f(s)+'/'+f(e)+'&details='+encodeURIComponent(d)+'&ctz=Europe/Oslo';a.target='_blank';a.rel='noopener';});
    var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Det lille pusterommet//Lunsjpause//NO','BEGIN:VEVENT','UID:lunsjpause-2026-12-09@detlillepusterommet.no','DTSTAMP:'+f(Date.now()),'DTSTART:'+f(s),'DTEND:'+f(e),'SUMMARY:'+t,'DESCRIPTION:'+d,'END:VEVENT','END:VCALENDAR'].join('\\r\\n');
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
          <h1>Vi ses <em>onsdag kl. 12.00</em></h1>
          <p class="lead">Lenken til lunsjpausen ligger i e-posten jeg nettopp sendte deg. Finner du den ikke, så sjekk Reklame eller Søppelpost.</p>
          <p class="fx-btns"><a class="btn navy" href="#" data-gcal>Legg i Google Kalender</a> <a class="btn ghost" href="#" data-ics>Apple og Outlook</a></p>
          <h2>Én ting før onsdag</h2>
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
          <h1>Opptaket ligger ute <em>til torsdag kl. 23.59</em></h1>
          <p class="lead">Du kan se hele lunsjpausen i opptaket, også spørsmålene.</p>
          <p><a class="btn" href="#" data-link="video">Se opptaket</a></p>
        </div>
        <div data-state-show="closed" hidden>
          <h1>Påmeldingen er stengt</h1>
          <p class="lead">Takk for at du var innom. Jeg ønsker deg en fredelig jul.</p>
        </div>
        <div class="bye">
          <img src="https://haphuongharley-wq.github.io/maren-bw-2026-review/pages/img/maren-portrett-128.jpg" alt="Maren Kvalvaag-Toven" width="64" height="64" loading="lazy">
          <div><p data-state-show="prelive">Vi snakkes onsdag,</p><p class="sig">Klem fra Maren</p></div>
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
    {name:'live',from:'2026-12-09T12:00'},
    {name:'etter',from:'2026-12-09T12:45'},
    {name:'closed',from:'2026-12-11T00:00'}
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
    live     12:00 to 12:44 (live link, day 1 offer open straight away)
    d1       12:45 to 23:59 (day 1 price; the recording replaces the julevideo once CONFIG.recording.src is set,
             until then «Opptaket kommer i ettermiddag»)
    d2       Thu 10 Dec (day 2 price)      closed  from Fri 11 Dec
  Sale days d1/d2 are video first: the offer opens on «Se tilbudet ↓», on #tilbud, or if this browser opened it before.
  Preview: ?state=prelive|live|d1|d1opptak|d2|closed (d1opptak = d1 with the recording; previews use the julevideo as stand-in).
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
          <p><b>Lunsjpause med Maren</b> onsdag kl. 12.00. 45 minutter live, gratis.</p>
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

{offer}  </div>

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
    {{name:'live',from:'2026-12-09T12:00'}},
    {{name:'d1',from:'2026-12-09T12:45'}},
    {{name:'d2',from:'2026-12-10T00:00'}},
    {{name:'closed',from:'2026-12-11T00:00'}}
  ];
  var END={{live:'2026-12-09T23:59',d1:'2026-12-09T23:59',d2:'2026-12-10T23:59'}},KEY='bw26-r2-offer-seen';
"""
video_tail = """  // ---- page ----
""" + RELOAD + """  var alias=preview==='d1opptak',state=alias?'d1':resolve(STATES);
  apply(state);if(alias)root.setAttribute('data-state','d1opptak');
  if(/github\\.io|^file:/.test(location.href))CONFIG.reg='registrering.html';
  root.querySelectorAll('[data-link]').forEach(function(a){a.href=CONFIG[a.getAttribute('data-link')]||'#';});
  countdowns({live:'2026-12-09T12:00',end:END[state]});nextReload();
  var day={live:1,d1:1,d2:2}[state];
  if(!day)return;
  var P=CONFIG['day'+day];
  root.querySelectorAll('[data-price]').forEach(function(el){el.textContent=P[el.getAttribute('data-price')];});
  root.querySelectorAll('[data-buy]').forEach(function(a){var k=a.getAttribute('data-buy');a.href=P[k==='split'?'splitUrl':k];});

  // Recording: from d1, once CONFIG.recording.src is set, it replaces the julevideo (previews: ?state=d1opptak)
  var v=root.querySelector('[data-sale-video] video'),rec=CONFIG.recording.src||(alias?CONFIG.vsl.src:'');
  function play(m){
    var src=m==='rec'?rec:CONFIG.vsl.src,poster=m==='rec'?(CONFIG.recording.poster||CONFIG.vsl.poster):CONFIG.vsl.poster;
    if(v.querySelector('source').src!==src){v.pause();v.querySelector('source').src=src;v.poster=poster;v.load();}
    root.querySelectorAll('[data-rec]').forEach(function(el){var k=el.getAttribute('data-rec');el.hidden=k==='wait'?!(state==='d1'&&!rec):k!==m;});
  }
  play(state!=='live'&&rec?'rec':'vsl');
  root.querySelectorAll('[data-vsl]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();play('vsl');});});

  // Video first: the offer opens on the button, on #tilbud, or if this browser opened it before. During the live it is open at once.
  var gate=root.querySelector('[data-gate]'),sticky=root.querySelector('[data-sticky]'),hero=root.querySelector('[data-sale-hero]');
  var calm=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function seen(){try{return localStorage.getItem(KEY)==='1';}catch(e){return false;}}
  function reveal(go){
    gate.hidden=false;root.classList.add('has-sticky');
    try{localStorage.setItem(KEY,'1');}catch(e){}
    if(go){var t=root.querySelector('#bli-med');t.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});t.querySelector('h2').focus({preventScroll:true});}
  }
  gate.hidden=true;
  if(location.hash==='#tilbud'||location.hash==='#bli-med')setTimeout(function(){reveal(true);},0);
  else if(state==='live'||(!preview&&seen()))reveal(false);
  root.querySelectorAll('[data-reveal]').forEach(function(a){
    a.addEventListener('click',function(e){e.preventDefault();reveal(true);history.replaceState(null,'',location.search+'#tilbud');});
  });
  window.addEventListener('hashchange',function(){if(location.hash==='#tilbud')reveal(true);});
  function bar(){sticky.classList.toggle('show',!gate.hidden&&hero.getBoundingClientRect().bottom<0);}
  window.addEventListener('scroll',bar,{passive:true});bar();
})();
</script>
"""
video_css_extra = EXTRA + """.bw .vhero .fx-count{justify-content:center;color:#c9d2e3;margin:0 0 18px}
.bw .price .tomorrow{margin:-4px 0 14px;font-size:.92rem;color:var(--slate)}
.bw .vhero .line{margin:18px 0 22px}
.bw .vhero .line a{color:var(--gold-l)}
"""
(R2/"video.html").write_text(video_head + css + video_css_extra + "</style>\n" + video_body + helpers + video_tail)
print("ok")
