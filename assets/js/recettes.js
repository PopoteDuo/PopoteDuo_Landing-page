/* Popote Duo · pages recettes (POP-368) : la barre vers l'appli, en bas de l'écran.
   La mesure d'audience, le bandeau « pas de cookie » et le reste viennent de main.js. */
(function(){
"use strict";
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));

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
