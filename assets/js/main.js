/* Popote Duo · landing page : Gari animée, repères de défilement, démo du mode cuisine. Les boutons mènent à l'appli (popoteduo.app). */
(function(){
"use strict";
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
/* ---------- Réglages à remplir avant la mise en ligne (voir LISEZMOI.md) ---------- */
const CONFIG={
  // Mesure d'audience PostHog (POP-152), le même projet que l'appli (POP-124) : région UE, sans cookie.
  // `key` est le « project token » du projet PostHog : il est public, l'appli l'envoie aussi à chaque visiteur.
  // Seulement sur le site en ligne (`host`). Mettre provider:'' pour ne rien mesurer.
  analytics:{provider:'posthog',key:'phc_xHAzxjfVGfveBKPR9pSABzgAYnubjBPfjwGuXUXrGTAs',api:'https://eu.i.posthog.com',host:'popoteduo.app'}
};
// Racine du site, déduite de l'adresse de ce script : la page anglaise (en/) trouve ainsi les mêmes fichiers.
const BASE=document.currentScript?new URL('../../',document.currentScript.src).href:'';

/* ---------- Langue : la page française (/) ou anglaise (/en) ---------- */
const LANG=document.documentElement.lang.indexOf('en')===0?'en':'fr';
const T={
  fr:{step:(i,n)=>`Étape ${i} sur ${n}`,done:'Recette terminée',speaking:'Gari parle…',listen:'Écouter Gari',listenGari:'Écouter Gari',
    chip:{kid:'À toi, Léo',adult:'Au tour de Maman',together:'Ensemble'},forAdult:'Pour Maman',meanwhile:'Pendant ce temps, Léo : ',
    stepDone:'C’est fait\u00a0!',adultDone:'Maman a fini',ready:'C’est prêt\u00a0!',timer:m=>`Minuteur de ${m} min`,timerHint:'Gari compte avec toi.',
    noVoice:'Voix indisponible ici',bravo:'Bravo ! Le cookie géant est prêt.',
    hello:'Coucou, moi c’est Gari !',hop:'Hop !',giggle:'Hihi, ça chatouille !',boing:'Boing !'},
  en:{step:(i,n)=>`Step ${i} of ${n}`,done:'Recipe complete',speaking:'Gari is talking…',listen:'Listen to Gari',listenGari:'Listen to Gari',
    chip:{kid:'Your turn, Léo',adult:'Mum’s turn',together:'Together'},forAdult:'For Mum',meanwhile:'Meanwhile, Léo: ',
    stepDone:'Done!',adultDone:'Mum’s done',ready:'It’s ready!',timer:m=>`${m}-minute timer`,timerHint:'Gari counts with you.',
    noVoice:'Voice not available here',bravo:'Well done! The giant cookie is ready.',
    hello:'Hi, I’m Gari!',hop:'Hop!',giggle:'Hee hee, that tickles!',boing:'Boing!'}
}[LANG];
// Sélecteur FR / EN : le choix est retenu et passe avant la langue du navigateur (voir la barre de langue plus bas).
document.addEventListener('click',e=>{
  const a=e.target.closest('[data-lang]');if(!a)return;
  try{localStorage.setItem('popote-lang',a.dataset.lang)}catch(_){}
  e.preventDefault();location.href=a.href+location.hash;
});

// Barre de langue (POP-190) : pas de redirection, que Google déconseille. Si la langue retenue, sinon celle du
// navigateur, n'est pas celle de la page, on propose l'autre version. Fermer la barre retient la langue de la page.
(()=>{
  const bar=$('#langbar');if(!bar)return;
  let c=null;try{c=localStorage.getItem('popote-lang')}catch(_){}
  const b=((navigator.languages&&navigator.languages[0])||navigator.language||'fr').toLowerCase();
  if((c||(b.indexOf('fr')===0?'fr':'en'))===LANG)return;
  const root=document.documentElement;
  const place=()=>root.classList.toggle('langbar-on',!bar.hidden&&scrollY<bar.offsetHeight);
  bar.hidden=false;place();addEventListener('scroll',place,{passive:true});
  bar.querySelector('.langbar-close').addEventListener('click',()=>{
    try{localStorage.setItem('popote-lang',LANG)}catch(_){}
    bar.hidden=true;place();
  });
})();

const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Mesure d'audience ---------- */
// Chargée après la page, uniquement si elle est réglée. Les événements ne contiennent jamais de donnée personnelle.
// Les mêmes réglages que l'appli (apps/web/src/lib/analytics.ts) : seulement les pages vues, sans cookie,
// sans profil de personne, sans capture automatique ni enregistrement de session, et rien si le navigateur
// demande à ne pas être pisté (« Do Not Track », « Global Privacy Control »). Le navigateur envoie
// directement à PostHog : le pays est le vrai (à travers le relais de l'appli, il ne le serait pas).
// Rien en local ni sur les préversions : seulement sur l'adresse en ligne.
// Le choix fait dans le bandeau (POP-147) : « non », on ne compte pas ce visiteur.
const MESURE_KEY='popote-mesure';
function mesureChoice(){try{return localStorage.getItem(MESURE_KEY)}catch(_){return null}}
function loadAnalytics(){
  const a=CONFIG.analytics;
  if(a.provider!=='posthog'||!a.key||location.hostname!==a.host)return;
  if(mesureChoice()==='non'||window.posthog)return;
  if(navigator.doNotTrack==='1'||window.doNotTrack==='1'||navigator.globalPrivacyControl===true)return;
  // Les adresses partent sans paramètres ni « #… ».
  const clean=v=>typeof v==='string'?v.split(/[?#]/,1)[0]:v;
  const config={
    api_host:a.api,defaults:'2026-08-30',cookieless_mode:'always',person_profiles:'never',
    capture_pageview:true,autocapture:false,capture_dead_clicks:false,capture_heatmaps:false,
    capture_exceptions:false,capture_performance:false,disable_session_recording:true,disable_surveys:true,
    disable_product_tours:true,disable_conversations:true,disable_web_experiments:true,
    disable_external_dependency_loading:true,advanced_disable_flags:true,respect_dnt:true,
    before_send:e=>{if(!e)return e;const p={};for(const[k,v]of Object.entries(e.properties||{}))p[k]=/url|pathname|referrer/i.test(k)?clean(v):v;return Object.assign({},e,{properties:p,$set:undefined,$set_once:undefined})}
  };
  // Le chargeur officiel de PostHog lit cette file au démarrage (« snippet » réduit à l'initialisation).
  window.posthog=Object.assign([],{_i:[[a.key,config]],__SV:1});
  const s=document.createElement('script');s.async=true;s.crossOrigin='anonymous';
  s.src=a.api.replace('.i.posthog.com','-assets.i.posthog.com')+'/static/array.js';
  document.head.appendChild(s);
}
// Événements (démo, Gari) : comme dans l'appli, seulement les pages vues sont mesurées ; rien d'autre ne part.
function track(name,props){}
addEventListener('load',()=>setTimeout(loadAnalytics,1200),{once:true});

/* ---------- Bandeau « pas de cookie » (POP-147) ---------- */
// La mesure se passe de cookie et de consentement (CNIL) : le bandeau ne demande pas d'accord, il dit
// ce qui est compté et permet de ne pas l'être, en un geste. Il s'affiche une fois, sans cacher la
// page ni prendre le focus ; le lien « Mesure d'audience » du pied de page le rouvre. Le choix reste
// sur l'appareil (stockage local), ce qui n'est pas un traceur.
function initMesure(){
  const el=$('#mesure');if(!el)return;
  const show=focus=>{el.hidden=false;if(focus)el.querySelector('[data-mesure]').focus()};
  // Le focus quitte le bandeau fermé pour le lien du pied de page, sans y faire défiler la page (POP-208).
  const hide=()=>{const inside=el.contains(document.activeElement);el.hidden=true;if(inside)$('[data-mesure-ouvrir]')?.focus({preventScroll:true})};
  if(!mesureChoice())setTimeout(()=>show(false),RM?0:900);
  el.addEventListener('click',e=>{
    const b=e.target.closest('[data-mesure]');if(!b)return;
    const choice=b.dataset.mesure;
    try{localStorage.setItem(MESURE_KEY,choice)}catch(_){}
    // PostHog déjà chargé : on l'arrête ou on le relance ; sinon, loadAnalytics lit le choix.
    const ph=window.posthog;
    if(choice==='non')ph?.opt_out_capturing?.();
    else if(ph?.opt_in_capturing)ph.opt_in_capturing();else loadAnalytics();
    hide();
  });
  document.addEventListener('click',e=>{if(e.target.closest('[data-mesure-ouvrir]')){e.preventDefault();show(true)}});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&!el.hidden)hide()});
}
initMesure();

/* ---------- Gari ---------- */
// Gari est le dessin « pop » de l'appli (outils/dessiner-gari.py), devant son soleil.
// Le relief vient du soleil, qui s'incline en 3D (CSS) vers ce que Gari regarde, avec Gari qui flotte devant,
// et du visage, des graines et des feuilles qui se décalent chacun à leur profondeur.
// Au repos, Gari respire en CSS (joué par la carte graphique) et le script dort : il ne se réveille que pour
// un clignement, un salut, un coup d'œil, ou quand on la touche, la tire ou bouge la souris près d'elle.
// Le dessin n'est donc redessiné que pendant ces gestes, ce qui garde la page fluide, y compris sur Firefox.
function initMascotte(){
  const el=$('#mascotte'), sun=$('#spotHero'), hero=$('#top');
  if(!el||!sun) return;
  const q=c=>el.querySelector(c);
  const P={corps:q('.m-corps'),ombre:q('.m-ombre'),brasG:q('.m-bras-g'),brasD:q('.m-bras-d'),visage:q('.m-visage'),
    graines:q('.m-graines'),reflet:q('.m-reflet'),yeux:q('.m-yeux'),joie:q('.m-joie'),
    bouche:q('.m-bouche'),boucheJoie:q('.m-bouche-joie'),boucheO:q('.m-bouche-o'),couronne:q('.m-couronne'),bulle:q('.m-bulle')};
  if(!P.corps) return;


  // Le pointeur, en pixels dans la fenêtre. Sur écran tactile, il ne bouge qu'au toucher : Gari regarde alors seule autour d'elle.
  const ptr={x:0,y:0,at:-1e9,touch:true};
  addEventListener('pointermove',e=>{ptr.x=e.clientX;ptr.y=e.clientY;ptr.at=performance.now();ptr.touch=e.pointerType==='touch';if(!ptr.touch&&visible)wake()},{passive:true});

  // Tirer Gari : elle s'étire, puis revient comme un ressort. Sur mobile, seulement à l'horizontale :
  // un glissement vertical fait toujours défiler la page (touch-action: pan-y dans le CSS).
  const pull={x:0,y:0,vx:0,vy:0,tx:0,ty:0};
  let drag=null, noClick=false, unit=1;
  const lim=v=>v/(1+Math.abs(v)/110);
  sun.addEventListener('pointerdown',e=>{
    if(e.button>0)return;
    drag={id:e.pointerId,x0:e.clientX,y0:e.clientY,moved:false};
    try{sun.setPointerCapture(e.pointerId)}catch(_){}
    wake();
  });
  sun.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag.id)return;
    const dx=e.clientX-drag.x0, dy=e.pointerType==='touch'?0:e.clientY-drag.y0;
    if(!drag.moved&&Math.hypot(dx,dy)>8){drag.moved=true;sun.classList.add('grab')}
    if(drag.moved){pull.tx=dx/unit;pull.ty=dy/unit}
  });
  const end=e=>{
    if(!drag||e.pointerId!==drag.id)return;
    if(drag.moved){
      noClick=true;setTimeout(()=>{noClick=false});
      if(Math.hypot(pull.x,pull.y)>26)react('boing');
    }
    sun.classList.remove('grab');pull.tx=pull.ty=0;drag=null;
  };
  sun.addEventListener('pointerup',end);sun.addEventListener('pointercancel',end);
  sun.addEventListener('click',()=>{if(!noClick)react()});

  // Toucher Gari : un saut de joie ou un fou rire, en alternance, avec une bulle.
  let jump=0, giggle=0, boing=0, nReact=0, said=false, bulleT=0;
  function say(txt){
    P.bulle.textContent=txt;P.bulle.classList.add('on');
    clearTimeout(bulleT);bulleT=setTimeout(()=>P.bulle.classList.remove('on'),1900);
  }
  function react(kind){
    if(kind==='boing'){boing=1;say(T.boing)}
    else if(nReact++%2===0){jump=1;say(said?T.hop:T.hello);said=true}
    else giggle=1,say(T.giggle);
    if(kind!=='boing')track('Gari touchée');
    wake();
  }

  let blink=0, wave=0, wasNear=false, last=0, expr=-1, raf=0, visible=true, tf='';
  const look={x:0,y:0}, gaze={x:0,y:0};
  const set=(n,v)=>{if(n._t!==v){n._t=v;n.setAttribute('transform',v)}};
  const show=(n,v)=>n.setAttribute('visibility',v?'visible':'hidden');
  const r=v=>Math.round(v*10)/10, r3=v=>Math.round(v*1000)/1000;
  const M=RM?0:1; // avec « Réduire les animations », Gari change seulement d'expression

  // Les petits gestes du repos, à intervalles irréguliers, seulement quand le haut de page est visible.
  function every(min,max,fn){const go=()=>setTimeout(()=>{if(visible&&document.visibilityState!=='hidden'){fn();wake()}go()},min+Math.random()*(max-min));go()}
  if(!RM){
    every(3000,6000,()=>{blink=1});
    every(9000,15000,()=>{if(wave<=0)wave=1});
    every(3500,7000,()=>{const c=Math.random()<.3;gaze.x=c?0:Math.random()*1.4-.7;gaze.y=c?0:Math.random()*.7-.35});
  }

  function frame(now){
    raf=0;
    const dt=last?Math.min(.05,(now-last)/1000):1/60;last=now;const t=now/1000;
    const box=sun.getBoundingClientRect(), W=box.width;
    unit=Math.max(.01,W*.78/220); // pixels par unité du dessin
    const cx=box.left+W/2, cy=box.top+W/2;

    // Où regarde Gari (de -1 à 1) : vers où on la tire ; sinon la souris si elle a bougé il y a moins de 4 s ;
    // sinon un point choisi de temps en temps, qu'elle rejoint puis fixe.
    const fresh=!ptr.touch&&now-ptr.at<4000;
    let gx, gy;
    if(drag&&drag.moved){gx=clamp(pull.tx/70,-1,1);gy=clamp(pull.ty/70,-1,1)}
    else if(fresh){const R=Math.max(200,W*.8);gx=(ptr.x-cx)/R;gy=(ptr.y-cy)/R;const m=Math.hypot(gx,gy);if(m>1){gx/=m;gy/=m}}
    else{gx=gaze.x;gy=gaze.y}
    const lk=1-Math.exp(-dt*(fresh||drag?8:9));
    look.x+=(gx*M-look.x)*lk;look.y+=(gy*M-look.y)*lk;
    const settled=Math.abs(gx*M-look.x)+Math.abs(gy*M-look.y)<.01;
    const lx=look.x, ly=look.y;

    // Gari s'incline vers ce qu'elle regarde, comme posée devant son soleil.
    const nt=`rotateX(${r(-ly*12)}deg) rotateY(${r(lx*16)}deg) translateZ(30px)`;
    if(nt!==tf){tf=nt;el.style.transform=nt}

    // Le ressort quand on la tire (deux demi-pas : plus stable quand une image arrive en retard).
    for(let i=0;i<2;i++){const h=dt/2;
      pull.vx+=(190*(lim(pull.tx)-pull.x)-11*pull.vx)*h;pull.x+=pull.vx*h;
      pull.vy+=(190*(lim(pull.ty)-pull.y)-11*pull.vy)*h;pull.y+=pull.vy*h;}
    if(RM){pull.x=lim(pull.tx);pull.y=lim(pull.ty);pull.vx=pull.vy=0}

    // Le corps : saut, fou rire, étirement quand on la tire ; les pieds restent au sol.
    jump=Math.max(0,jump-dt*1.5);giggle=Math.max(0,giggle-dt/1.3);boing=Math.max(0,boing-dt*1.2);
    const jh=Math.sin(jump*Math.PI)*M, squash=1+Math.sin(jump*Math.PI*2)*.07*M;
    const stretch=clamp(1-pull.y/190,.75,1.3);
    const sy=squash*stretch, sx=1/Math.sqrt(squash*stretch)*(1-Math.abs(lx)*.03);
    const lean=r(clamp(-Math.atan2(pull.x,140)*57.3,-32,32));
    const tilt=r((lx*3+Math.sin(t*38)*7*giggle)*M);
    set(P.corps,`translate(${r(pull.x*.25)} ${r(-jh*38)}) rotate(${tilt}) skewX(${lean}) scale(${r3(sx)} ${r3(sy)})`);
    set(P.ombre,`scale(${Math.round((1-jh*.45)*100)/100} 1)`);

    // L'expression : surprise quand on la tire, joie après une réaction.
    const surpris=!!(drag&&drag.moved);
    const joie=!surpris&&(jump>.02||giggle>0||boing>0);
    const ex=surpris?2:joie?1:0;
    if(ex!==expr){expr=ex;show(P.yeux,ex!==1);show(P.joie,ex===1);show(P.bouche,ex===0);show(P.boucheJoie,ex===1);show(P.boucheO,ex===2)}

    // Les bras : un salut quand la souris s'approche, et de temps en temps ; levés de joie ; agités de surprise.
    const near=fresh&&Math.hypot(ptr.x-cx,ptr.y-cy)<W*.45;
    if(!RM&&near&&!wasNear&&wave<=0)wave=1;
    wasNear=near;
    wave=Math.max(0,wave-dt/1.6);
    const waving=Math.sin((1-wave)*Math.PI*5)*18*Math.sin(wave*Math.PI);
    const flail=surpris?Math.sin(t*16)*12:0;
    set(P.brasD,`rotate(${r((waving-(joie?14:0)-(surpris?20:0)+flail)*M)} 48 -70)`);
    set(P.brasG,`rotate(${r(((joie?120:0)+(surpris?60:0)-flail)*M)} -50 -58)`);

    // Le relief : le visage se décale le plus, puis les feuilles et les graines ; le reflet glisse en sens inverse.
    set(P.visage,`translate(${r(lx*7)} ${r(ly*4)})`);
    set(P.graines,`translate(${r(lx*2.6)} ${r(ly*1.5)})`);
    set(P.reflet,`translate(${r(-lx*2)} ${r(-ly*1.2)})`);
    set(P.couronne,`rotate(${r(-lx*4-lean*.4)} 0 -120) translate(${r(lx*2.4)} ${r(ly*1)})`);

    // Les yeux clignent.
    blink=Math.max(0,blink-dt*7);
    set(P.yeux,`translate(0 -78) scale(1 ${Math.round((1-Math.sin(blink*Math.PI)*.9)*100)/100}) translate(0 78)`);

    // On continue tant qu'un geste est en cours ; sinon le script dort jusqu'au prochain.
    const busy=jump>0||giggle>0||boing>0||blink>0||wave>0||drag||!settled||Math.abs(pull.x)+Math.abs(pull.y)+Math.abs(pull.vx)+Math.abs(pull.vy)>.3;
    if(visible&&busy&&document.visibilityState!=='hidden')raf=requestAnimationFrame(frame);
    else last=0;
  }
  function wake(){if(!raf){last=0;raf=requestAnimationFrame(frame)}}
  // Rien ne bouge quand le haut de page n'est pas à l'écran (y compris la respiration, en CSS).
  if('IntersectionObserver' in window){
    new IntersectionObserver(([en])=>{visible=en.isIntersecting;hero.classList.toggle('pause',!visible);if(visible)wake()}).observe(hero);
  }
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')wake()});
  wake();
}
initMascotte();

// Compteur de diagnostic, visible seulement avec ?fps dans l'adresse : images par seconde.
if(/[?&]fps/.test(location.search)){
  const box=document.body.appendChild(Object.assign(document.createElement('div'),{style:'position:fixed;left:8px;bottom:8px;z-index:99;padding:6px 10px;border-radius:10px;background:#000c;color:#fff;font:700 13px/1.3 system-ui;pointer-events:none'}));
  let n=0,t0=0;const f=now=>{n++;if(!t0)t0=now;if(now-t0>=1000){box.textContent=Math.round(n*1000/(now-t0))+' i/s';n=0;t0=now}requestAnimationFrame(f)};requestAnimationFrame(f);
}

/* ---------- Repères de défilement ---------- */
// Le point de la section à l'écran s'allume ; le bouton « retour en haut » apparaît après le haut de page.
const dots=$$('.dots a'), toTop=$('#toTop');
if('IntersectionObserver' in window){
  const io=new IntersectionObserver(es=>es.forEach(en=>{
    if(!en.isIntersecting)return;
    const id=en.target.id;
    dots.forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+id));
    toTop.classList.toggle('on',id!=='top');
  }),{rootMargin:'-45% 0px -50% 0px'});
  dots.forEach(a=>{const s=document.getElementById(a.getAttribute('href').slice(1));if(s)io.observe(s)});
}

/* ---------- Apparitions au scroll ---------- */
// Une seule fois par élément, en fondu et montée légère (CSS) ; sans animation si le système le demande.
document.documentElement.classList.add('js');
if(!RM&&'IntersectionObserver' in window){
  const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target)}}),{rootMargin:'0px 0px -8% 0px'});
  $$('[data-reveal]').forEach(el=>io.observe(el));
}else $$('[data-reveal]').forEach(el=>el.classList.add('in'));

// Le manifeste se colore mot à mot au fil du scroll : le navigateur s'en charge seul (CSS animation-timeline).
// Ici, on découpe seulement le texte en mots.
(function(){
  const p=$('.manif');if(!p||!CSS.supports||!CSS.supports('animation-timeline','view()'))return;
  const walk=node=>{
    Array.from(node.childNodes).forEach(n=>{
      if(n.nodeType===3){
        const frag=document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(w=>{
          if(!w)return;
          if(/^\s+$/.test(w)){frag.appendChild(document.createTextNode(w));return}
          const s=document.createElement('span');s.className='mot';s.textContent=w;frag.appendChild(s);
        });
        n.replaceWith(frag);
      }else if(n.nodeType===1)walk(n);
    });
  };
  walk(p);
})();

/* ---------- Démo du mode cuisine ---------- */
// L'écran d'une étape, comme dans l'appli (POP-197) : les vraies étapes du « Cookie géant au chocolat »
// publié dans Sanity, telles que l'app les montre à Léo (il sait peser, mélanger et verser) et à Maman.
// Les dessins des étapes sont ceux de l'app (GestureIcon et StepIconArt de apps/web, rendus en SVG).
const ART=["<svg width=\"130\" height=\"130\" viewBox=\"-4 -4 56 56\" overflow=\"visible\" aria-hidden=\"true\"><defs><filter id=\"art-sticker_R_0_\" x=\"-25%\" y=\"-25%\" width=\"150%\" height=\"150%\"><feMorphology in=\"SourceAlpha\" operator=\"dilate\" radius=\"4.2\" result=\"m\"></feMorphology><feGaussianBlur in=\"m\" stdDeviation=\".7\" result=\"b\"></feGaussianBlur><feComponentTransfer in=\"b\" result=\"s\"><feFuncA type=\"linear\" slope=\"6\" intercept=\"-2.2\"></feFuncA></feComponentTransfer><feFlood flood-color=\"#FFFCF6\"></feFlood><feComposite in2=\"s\" operator=\"in\" result=\"bord\"></feComposite><feDropShadow in=\"bord\" dx=\"0\" dy=\"3\" stdDeviation=\"1.6\" flood-color=\"#0F2A1F\" flood-opacity=\".45\" result=\"o\"></feDropShadow><feMerge><feMergeNode in=\"o\"></feMergeNode><feMergeNode in=\"SourceGraphic\"></feMergeNode></feMerge></filter></defs><g filter=\"url(#art-sticker_R_0_)\"><path d=\"M5 22 L43 22 Q42 42 24 42 Q6 42 5 22Z\" fill=\"#FFFCF6\"></path><path d=\"M24 22 L43 22 Q42 42 24 42 Q34 33 24 22Z\" fill=\"#DDCFB4\"></path><rect x=\"3\" y=\"19\" width=\"42\" height=\"6\" rx=\"3\" fill=\"#F2A65A\"></rect><path d=\"M18 14 Q16 10 18 6 M26 14 Q24 10 26 6\" fill=\"none\" stroke=\"#DDCFB4\" stroke-width=\"2.4\" stroke-linecap=\"round\"></path></g></svg>", "<svg width=\"150\" height=\"150\" viewBox=\"0 0 48 48\" aria-hidden=\"true\"><rect x=\"6\" y=\"30\" width=\"36\" height=\"12\" rx=\"6\" fill=\"#7A4BFF\"></rect><path d=\"M12 30 L16 18 L32 18 L36 30Z\" fill=\"#5328E0\"></path><ellipse cx=\"24\" cy=\"24\" rx=\"5\" ry=\"5\" fill=\"#FFFFFF\"></ellipse><path d=\"M24 24 L27 21\" fill=\"none\" stroke=\"#FF2E54\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"></path><ellipse cx=\"24\" cy=\"15\" rx=\"16\" ry=\"3.5\" fill=\"#FFC414\"></ellipse></svg>", "<svg width=\"150\" height=\"150\" viewBox=\"0 0 48 48\" aria-hidden=\"true\"><path d=\"M6 24 L42 24 Q41 40 24 40 Q7 40 6 24Z\" fill=\"#FF8317\"></path><path d=\"M24 24 L42 24 Q41 40 24 40Z\" fill=\"#E05A00\" opacity=\"0.6\"></path><ellipse cx=\"24\" cy=\"24\" rx=\"18\" ry=\"4\" fill=\"#FFC414\"></ellipse><g transform=\"translate(30 18) rotate(28)\"><rect x=\"-2.5\" y=\"0\" width=\"5\" height=\"18\" rx=\"2.5\" fill=\"#9A5B33\"></rect><path d=\"M-6 0 Q-8 -14 0 -18 Q8 -14 6 0 M-2 0 Q-3 -13 0 -18 Q3 -13 2 0\" fill=\"none\" stroke=\"#C8D2E6\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"></path></g></svg>", "<svg width=\"150\" height=\"150\" viewBox=\"0 0 48 48\" aria-hidden=\"true\"><g transform=\"translate(17 17) rotate(-50)\"><rect x=\"-8\" y=\"-14\" width=\"16\" height=\"26\" rx=\"5\" fill=\"#2E7BFF\"></rect><rect x=\"-5\" y=\"-20\" width=\"10\" height=\"7\" rx=\"3\" fill=\"#1656D8\"></rect><rect x=\"-5\" y=\"-4\" width=\"4\" height=\"10\" rx=\"2\" fill=\"#FFFFFF\" opacity=\"0.6\"></rect></g><path d=\"M30 11 Q34 16 34 24\" fill=\"none\" stroke=\"#2E7BFF\" stroke-width=\"3.4\" stroke-linecap=\"round\" stroke-linejoin=\"round\"></path><path d=\"M24 26 L44 26 L41 43 L27 43Z\" fill=\"#BFE6FF\"></path><path d=\"M25.4 32 L42.6 32 L41 43 L27 43Z\" fill=\"#2E7BFF\"></path></svg>", "<svg width=\"130\" height=\"130\" viewBox=\"-4 -4 56 56\" overflow=\"visible\" aria-hidden=\"true\"><defs><filter id=\"art-sticker_R_0_\" x=\"-25%\" y=\"-25%\" width=\"150%\" height=\"150%\"><feMorphology in=\"SourceAlpha\" operator=\"dilate\" radius=\"4.2\" result=\"m\"></feMorphology><feGaussianBlur in=\"m\" stdDeviation=\".7\" result=\"b\"></feGaussianBlur><feComponentTransfer in=\"b\" result=\"s\"><feFuncA type=\"linear\" slope=\"6\" intercept=\"-2.2\"></feFuncA></feComponentTransfer><feFlood flood-color=\"#FFFCF6\"></feFlood><feComposite in2=\"s\" operator=\"in\" result=\"bord\"></feComposite><feDropShadow in=\"bord\" dx=\"0\" dy=\"3\" stdDeviation=\"1.6\" flood-color=\"#0F2A1F\" flood-opacity=\".45\" result=\"o\"></feDropShadow><feMerge><feMergeNode in=\"o\"></feMergeNode><feMergeNode in=\"SourceGraphic\"></feMergeNode></feMerge></filter></defs><rect x=\"6\" y=\"18\" width=\"36\" height=\"12\" rx=\"6\" fill=\"#E8B07A\"></rect><rect x=\"2\" y=\"21\" width=\"8\" height=\"6\" rx=\"3\" fill=\"#9A5B33\"></rect><rect x=\"38\" y=\"21\" width=\"8\" height=\"6\" rx=\"3\" fill=\"#9A5B33\"></rect><ellipse cx=\"24\" cy=\"40\" rx=\"18\" ry=\"3.5\" fill=\"#FFC414\" opacity=\"0.6\"></ellipse><rect x=\"14\" y=\"20\" width=\"20\" height=\"3\" rx=\"1.5\" fill=\"#FFFFFF\" opacity=\"0.4\"></rect></svg>", "<svg width=\"150\" height=\"150\" viewBox=\"0 0 48 48\" aria-hidden=\"true\"><rect x=\"6\" y=\"8\" width=\"36\" height=\"34\" rx=\"7\" fill=\"#FF8317\"></rect><rect x=\"6\" y=\"8\" width=\"36\" height=\"10\" rx=\"5\" fill=\"#E05A00\"></rect><ellipse cx=\"14\" cy=\"13\" rx=\"2.4\" ry=\"2.4\" fill=\"#FFC414\"></ellipse><ellipse cx=\"24\" cy=\"13\" rx=\"2.4\" ry=\"2.4\" fill=\"#FFC414\"></ellipse><ellipse cx=\"34\" cy=\"13\" rx=\"2.4\" ry=\"2.4\" fill=\"#FFC414\"></ellipse><rect x=\"11\" y=\"21\" width=\"26\" height=\"17\" rx=\"4\" fill=\"#FFE9D6\"></rect><rect x=\"16\" y=\"29\" width=\"16\" height=\"6\" rx=\"3\" fill=\"#F2A65A\"></rect><rect x=\"15\" y=\"22.5\" width=\"18\" height=\"2.6\" rx=\"1.3\" fill=\"#9A5B33\"></rect></svg>", "<svg width=\"130\" height=\"130\" viewBox=\"-4 -4 56 56\" overflow=\"visible\" aria-hidden=\"true\"><defs><filter id=\"art-sticker_R_0_\" x=\"-25%\" y=\"-25%\" width=\"150%\" height=\"150%\"><feMorphology in=\"SourceAlpha\" operator=\"dilate\" radius=\"4.2\" result=\"m\"></feMorphology><feGaussianBlur in=\"m\" stdDeviation=\".7\" result=\"b\"></feGaussianBlur><feComponentTransfer in=\"b\" result=\"s\"><feFuncA type=\"linear\" slope=\"6\" intercept=\"-2.2\"></feFuncA></feComponentTransfer><feFlood flood-color=\"#FFFCF6\"></feFlood><feComposite in2=\"s\" operator=\"in\" result=\"bord\"></feComposite><feDropShadow in=\"bord\" dx=\"0\" dy=\"3\" stdDeviation=\"1.6\" flood-color=\"#0F2A1F\" flood-opacity=\".45\" result=\"o\"></feDropShadow><feMerge><feMergeNode in=\"o\"></feMergeNode><feMergeNode in=\"SourceGraphic\"></feMergeNode></feMerge></filter></defs><g filter=\"url(#art-sticker_R_0_)\"><ellipse cx=\"14\" cy=\"32\" rx=\"12\" ry=\"7\" fill=\"#FFFCF6\"></ellipse><ellipse cx=\"34\" cy=\"32\" rx=\"12\" ry=\"7\" fill=\"#FFFCF6\"></ellipse><path d=\"M8 30 L14 20 L20 30Z\" fill=\"#F2A65A\"></path><path d=\"M28 30 L34 20 L40 30Z\" fill=\"#F2A65A\"></path><path d=\"M8 30 L20 30 L19 27 L9 27Z\" fill=\"#D08638\"></path><path d=\"M28 30 L40 30 L39 27 L29 27Z\" fill=\"#D08638\"></path><path d=\"M24 6 C21 2 15 5 18 10 L24 15 L30 10 C33 5 27 2 24 6Z\" fill=\"#FF5FAE\"></path></g></svg>"];
const STEPS=LANG==='en'?[
  {role:"adult",title:"The adult gets ready",kid:"Get out the scales, the bowl and the spatula.",adult:"Take the butter out early so it softens. Crack and check the egg. Measure out the sugar, chocolate, baking powder and vanilla. Line the tin and preheat the oven to 180 °C."},
  {role:"kid",title:"Weigh the flour",kid:"Put the bowl down, set the scales to zero, add flour up to 180 g.",adult:"Steady the scales and check the zero, then the 180 g."},
  {role:"kid",title:"Make the dough",kid:"Mix the butter and the sugar, then keep going while Mum adds the rest.",adult:"Let the child work the butter and sugar; add the checked egg and the vanilla, then the flour and baking powder while they mix. Don’t overwork the dough."},
  {role:"kid",title:"Pour in the chips",kid:"Gently pour the chocolate chips into the bowl of dough.",adult:"Prepare an amount that’s easy to hold and steady the bowl of dough."},
  {role:"kid",title:"Spread it in the tin",kid:"Spread the dough with the back of the spoon.",adult:"Hold the tin steady and help get an even thickness."},
  {role:"together",title:"Into the oven",kid:"Stay with Mum, away from the oven.",adult:"Bake at 180 °C using oven gloves and start the timer. 20 to 25 min: golden edges and a set centre. Add time if needed. Let it rest 20 min before cutting.",timer:20},
  {role:"together",title:"It’s ready!",kid:"It’s ready! You can taste it if you like.",adult:"Serve at a suitable temperature. Confirm in the summary the skills your child really did. Cut it into 8 pieces yourself."}
]:[
  {role:"adult",title:"L’adulte prépare",kid:"Sors la balance, le saladier et la spatule.",adult:"Sortez le beurre à l’avance pour le ramollir. Cassez et vérifiez l’œuf. Prédosez sucre, chocolat, levure et vanille. Chemisez le moule et préchauffez le four à 180 °C."},
  {role:"kid",title:"Pèse la farine",kid:"Pose le bol, mets la balance à zéro, ajoute la farine jusqu’à 180 g.",adult:"Stabilisez la balance et vérifiez la tare puis la mesure de 180 g."},
  {role:"kid",title:"Prépare la pâte",kid:"Mélange le beurre et le sucre, puis continue pendant les ajouts de Maman.",adult:"Laissez l’enfant travailler beurre et sucre ; ajoutez l’œuf vérifié et la vanille, puis farine et levure pendant qu’il mélange. Évitez de trop travailler la pâte."},
  {role:"kid",title:"Verse les pépites",kid:"Verse doucement les pépites de chocolat dans le saladier de pâte.",adult:"Préparez une quantité adaptée à la prise en main et stabilisez le saladier de pâte."},
  {role:"kid",title:"Étale dans le moule",kid:"Étale la pâte avec le dos de la cuillère.",adult:"Stabilisez le moule et aidez à obtenir une épaisseur régulière."},
  {role:"together",title:"Au four",kid:"Reste avec Maman, à distance du four.",adult:"Enfournez à 180 °C avec des maniques et lancez le minuteur. Entre 20 et 25 min : bords dorés et centre pris. Prolongez si besoin. Laissez reposer 20 min avant de découper.",timer:20},
  {role:"together",title:"C’est prêt !",kid:"C’est prêt ! Tu peux goûter si tu veux.",adult:"Servez à une température adaptée. Confirmez dans le bilan les gestes effectivement réalisés par l’enfant. Découpez vous-même en 8 parts."}
];
// Gari selon le rôle, comme dans l'app : « oups » quand l'adulte agit, « bien joué » pour l'enfant, « coucou » ensemble.
const GARI={adult:'oups',kid:'bien-joue',together:'coucou'};
const lowerFirst=t=>t.charAt(0).toLowerCase()+t.slice(1);
let step=0;
const tsScreen=$('#tabScreen'), tsBox=$('#tsStepBox'), voiceBtn=$('#tsVoice'), nextBtn=$('#tsNext');
function cardsOf(s){
  const tip=`<p class="ts-tip"><img src="${BASE}assets/img/gari/coucou.svg" alt="" width="240" height="236">${s.kid}</p>`;
  const forAdult=`<p class="ts-for-adult"><b>${T.forAdult}</b>${s.adult}</p>`;
  const timer=s.timer?`<div class="ts-timer"><span class="ts-timer-ring">${s.timer}:00</span><p><strong>${T.timer(s.timer)}</strong><small>${T.timerHint}</small></p></div>`:'';
  if(s.role==='adult') return forAdult+`<p class="ts-meanwhile">${T.meanwhile}${lowerFirst(s.kid)}</p>`;
  if(s.role==='together') return tip+timer+forAdult;
  return tip+`<p class="ts-note"><b>${T.forAdult}&nbsp;:</b> ${s.adult}</p>`;
}
function spokenOf(s){return s.role==='adult'?`${s.title}. ${T.meanwhile}${s.kid}`:`${s.title}. ${s.kid}`}
function renderStep(){
  const s=STEPS[step];
  tsBox.dataset.role=s.role;
  $('#tsStep').textContent=T.step(step+1,STEPS.length);
  $('#tsArt').innerHTML=ART[step];
  $('#tsGari').src=BASE+'assets/img/gari/'+GARI[s.role]+'.svg';
  $('#tsChip span').textContent=T.chip[s.role];
  $('#tsTitle').textContent=s.title;
  $('#tsCards').innerHTML=cardsOf(s);
  $$('#tsDots i').forEach((d,i)=>{d.classList.toggle('on',i===step);d.classList.toggle('fait',i<step)});
  $('#tsPrev').disabled=step===0;
  nextBtn.firstChild.textContent=s.role==='adult'?T.adultDone:step===STEPS.length-1?T.ready:T.stepDone;
  nextBtn.classList.toggle('is-adult',s.role==='adult');
  if(!RM&&tsBox.animate) tsBox.animate([{transform:'translateX(24px)',opacity:.4},{transform:'none',opacity:1}],{duration:320,easing:'cubic-bezier(.2,0,0,1)'});
  stopVoice();
}
nextBtn.addEventListener('click',()=>{if(step<STEPS.length-1){step++;renderStep()}else{tsScreen.classList.add('is-done');$('#tsStep').textContent=T.done;$$('#tsDots i').forEach(d=>d.classList.add('fait'));stopVoice();track('Démo : terminée')}});
$('#tsPrev').addEventListener('click',()=>{if(step>0){step--;renderStep()}});
$('#tsRestart').addEventListener('click',()=>{step=0;tsScreen.classList.remove('is-done');$$('#badges button').forEach(b=>b.setAttribute('aria-pressed','false'));renderStep()});
$$('#badges button').forEach(b=>b.addEventListener('click',()=>b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')==='true'?'false':'true')));
// La voix de Gari : des consignes pré-enregistrées avec une voix de synthèse neuronale (outils/generer-voix.py),
// chargées seulement au premier appui. Si un fichier ne se lit pas, on se rabat sur la plus naturelle des voix de l'appareil.
const voice=new Audio();voice.preload='none';
let voiceBtnCur=null;
function setVoiceBtn(btn,on){if(!btn)return;btn.classList.toggle('speaking',on);const label=btn.querySelector('span');if(label)label.textContent=on?T.speaking:btn.dataset.label;else btn.setAttribute('aria-label',on?T.speaking:btn.dataset.label)}
function stopVoice(){voice.pause();try{speechSynthesis.cancel()}catch(e){}setVoiceBtn(voiceBtnCur,false);voiceBtnCur=null}
voice.addEventListener('ended',stopVoice);
function bestVoice(){
  const vs=('speechSynthesis' in window)?speechSynthesis.getVoices().filter(v=>v.lang.toLowerCase().indexOf(LANG)===0):[];
  const score=v=>(/natural|neural|premium|enhanced|online/i.test(v.name)?4:0)+(/denise|audrey|amélie|amelie|samantha|google/i.test(v.name)?2:0)+(/fr-FR|en-US|en-GB/i.test(v.lang)?1:0);
  return vs.sort((a,b)=>score(b)-score(a))[0]||null;
}
function speakFallback(text,btn){
  if(!('speechSynthesis' in window)){setVoiceBtn(btn,false);btn.title=T.noVoice;return}
  const u=new SpeechSynthesisUtterance(text);u.lang=LANG==='en'?'en-US':'fr-FR';u.rate=.92;u.pitch=1.08;
  const v=bestVoice();if(v)u.voice=v;
  u.onend=u.onerror=stopVoice;speechSynthesis.speak(u);
}
function playVoice(btn,clip,text){
  btn.classList.remove('hint');
  if(voiceBtnCur===btn){stopVoice();return}
  stopVoice();voiceBtnCur=btn;setVoiceBtn(btn,true);
  // Sans fichier enregistré (les étapes de la démo, POP-197) : la voix de l'appareil.
  if(!clip){speakFallback(text,btn);track('Démo : écouter',{etape:'voix-appareil'});return}
  voice.src=BASE+'assets/audio/'+(LANG==='en'?'en/':'')+clip+'.mp3';
  voice.play().then(()=>track('Démo : écouter',{etape:clip})).catch(()=>{if(voiceBtnCur===btn)speakFallback(text,btn)});
}
voiceBtn.dataset.label=T.listen;voiceBtn.classList.add('hint');
voiceBtn.addEventListener('click',()=>playVoice(voiceBtn,null,spokenOf(STEPS[step])));
const bravoBtn=$('#tsBravo');bravoBtn.dataset.label=T.listenGari;
bravoBtn.addEventListener('click',()=>playVoice(bravoBtn,'bravo',T.bravo));
renderStep();

})();

