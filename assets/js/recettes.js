/* Popote Duo · pages recettes (POP-368) : le choix de l'âge et la barre vers l'appli.
   La mesure d'audience, le bandeau « pas de cookie » et le reste viennent de main.js. */
(function(){
"use strict";
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));

/* ---------- L'âge de l'enfant ----------
   Comme dans l'appli (POP-264) : un geste trop tôt pour son âge n'est jamais fait par l'enfant.
   L'étape devient « Tu regardes » : l'adulte fait le geste, l'enfant observe. Rien n'est gardé :
   l'âge choisi ne sert qu'à cette page. */
const age=$('[data-age]');
if(age){
  const etapes=$$('.r-etapes .r-etape');
  const bilan=$('[data-bilan]');
  etapes.forEach(li=>{const p=li.querySelector('.c-enfant [data-texte]');if(p)p.dataset.original=p.textContent});
  const choisir=n=>{
    $$('[data-age-choix]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.ageChoix===n)));
    let mene=0,regarde=0,four=false;
    etapes.forEach(li=>{
      const besoin=+(li.dataset.age||0), role=li.dataset.role, geste=li.dataset.geste||'';
      const p=li.querySelector('.c-enfant [data-texte]');
      const tropTot=besoin>n;
      li.classList.toggle('is-regarde',tropTot);
      if(p)p.textContent=tropTot
        ?(role==='adult'?'Reste à côté de l’adulte et regarde comment il fait.':`Tu regardes\u00a0: l’adulte fait ce geste. Il sera pour toi à ${besoin}\u00a0ans.`)
        :p.dataset.original;
      if(role!=='adult'){if(tropTot)regarde++;else mene++}
      if(role==='adult'&&geste==='Le four'&&!tropTot)four=true;
    });
    const total=mene+regarde;
    let txt=`À ${n}\u00a0ans, votre enfant mène ${mene} étape${mene>1?'s':''} sur ${total}`;
    txt+=regarde?` et en regarde ${regarde}.`:', toutes les siennes.';
    if(four)txt+=' Il peut aussi enfourner avec des gants, à côté de vous.';
    bilan.textContent=txt+' Dans l’appli, son profil fait ce tri tout seul, à chaque recette.';
  };
  age.addEventListener('click',e=>{const b=e.target.closest('[data-age-choix]');if(b)choisir(+b.dataset.ageChoix)});
}

/* ---------- La barre vers l'appli (téléphone et tablette) ----------
   Elle apparaît une fois les ingrédients passés, et s'efface quand un autre bouton vers l'appli est à l'écran. */
const barre=$('#barreApp');
if(barre&&'IntersectionObserver' in window){
  const ingr=$('#ingredients'), cibles=[$('#appHaut'),$('#finApp')].filter(Boolean);
  let passe=false; const vus=new Set();
  const maj=()=>{barre.hidden=!(passe&&vus.size===0);document.body.classList.toggle('avec-barre',!barre.hidden)};
  new IntersectionObserver(es=>es.forEach(en=>{passe=!en.isIntersecting&&en.boundingClientRect.top<0;maj()})).observe(ingr);
  const io=new IntersectionObserver(es=>es.forEach(en=>{en.isIntersecting?vus.add(en.target):vus.delete(en.target);maj()}));
  cibles.forEach(c=>io.observe(c));
}
})();
