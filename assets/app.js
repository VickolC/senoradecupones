{
const COLORES=['#e11d5c','#10967a','#f57c00','#2563eb','#7c3aed','#08a0b4','#d97706'];
const PERFIL='https://www.mercadolibre.com.ar/social/vickol_coria';
const main=document.querySelector('main');
const base=main.dataset.base||'./';
const filtroPagina=main.dataset.filtro||'todos';
const grid=document.getElementById('cupones');
const gridV=document.getElementById('vencidos-grid');
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pesos=n=>'$'+Number(n).toLocaleString('es-AR');
const fecha=iso=>new Date(iso).toLocaleString('es-AR',{timeZone:'America/Argentina/Buenos_Aires',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'})+' hs';
let datos=[],filtro=filtroPagina==='todos'?'todos':filtroPagina,busca='',orden='destacados';

const vencido=c=>c.estado==='vencido'||(c.vence&&new Date(c.vence)<new Date());
function venceTxt(c){
  if(!c.vence)return 'Sin fecha informada';
  const ms=new Date(c.vence)-new Date();
  if(ms<=0)return 'Vencido';
  const h=Math.floor(ms/36e5);
  return h<48?`En ${h} h (${fecha(c.vence)})`:fecha(c.vence);
}
function card(c,i){
  const x=vencido(c);
  const est=x?['x','Vencido']:c.estado==='verificado'?['v','✓ Verificado']:['s','Sin verificar'];
  const link=c.link||PERFIL;
  return `<article class="cup${c.estado==='sin_verificar'&&!x?' sv':''}" style="--c:${COLORES[i%COLORES.length]}" data-tipo="${esc(c.tipo)}" data-estado="${esc(c.estado)}">
<div class="tk"><span class="est ${est[0]}">${est[1]}</span><div class="val">${esc(c.titulo)}</div><div class="ap">${esc(c.aplica)}</div></div>
<div class="bd"><div class="code"><span>${esc(c.codigo)}</span><button type="button" data-copiar="${esc(c.codigo)}" aria-label="Copiar el código ${esc(c.codigo)}">Copiar</button></div>
<dl class="dl"><dt>Compra mínima</dt><dd>${c.minimo?pesos(c.minimo):'No informada'}</dd><dt>Tope</dt><dd>${c.tope?pesos(c.tope):(c.tipo==='monto'?'No aplica':'No informado')}</dd><dt>Vence</dt><dd>${esc(venceTxt(c))}</dd></dl>
${c.nota?`<div class="src">${esc(c.nota)}</div>`:''}<div class="src">Fuente: ${esc(c.fuente)} · encontrado ${esc(fecha(c.encontrado))}</div>
${x?'':`<a class="btn ml go" href="${esc(link)}" target="_blank" rel="sponsored noopener">Usar en Mercado Libre</a>`}</div></article>`;
}
function pasa(c){
  if(filtro==='verificado'&&c.estado!=='verificado')return false;
  if(filtro==='sin_verificar'&&c.estado!=='sin_verificar')return false;
  if(filtro==='monto'&&c.tipo!=='monto')return false;
  if(filtro==='porcentaje'&&c.tipo!=='porcentaje')return false;
  if(filtro==='categoria'&&/todo mercado libre/i.test(c.aplica))return false;
  if(busca&&!(c.codigo+' '+c.aplica+' '+c.titulo).toLowerCase().includes(busca))return false;
  return true;
}
function ahorro(c,m){
  if(c.minimo&&m<c.minimo)return 0;
  let a=c.tipo==='monto'?c.valor:m*c.valor/100;
  if(c.tope)a=Math.min(a,c.tope);
  return Math.min(a,m);
}
function pintar(){if(!grid)return;
  const m=Number(document.getElementById('monto')?.value||0);
  let vig=datos.filter(c=>!vencido(c)&&pasa(c));
  const ven=datos.filter(vencido);
  if(orden==='ahorro'&&m)vig.sort((a,b)=>ahorro(b,m)-ahorro(a,m));
  else if(orden==='minimo')vig.sort((a,b)=>(a.minimo||0)-(b.minimo||0));
  else if(orden==='vence')vig.sort((a,b)=>(a.vence?new Date(a.vence):9e15)-(b.vence?new Date(b.vence):9e15));
  else vig.sort((a,b)=>(a.estado==='verificado'?0:1)-(b.estado==='verificado'?0:1));
  grid.innerHTML=vig.length?vig.map(card).join(''):'<div class="empty">No hay cupones con ese filtro ahora. Probá con “Todos” o volvé en un rato: revisamos cada hora.</div>';
  if(gridV){gridV.innerHTML=ven.map(card).join('');document.getElementById('vencidos').hidden=!ven.length;document.getElementById('nv').textContent=ven.length}
  const calc=document.getElementById('calc');
  if(calc){
    if(!m){calc.textContent='Escribí cuánto vas a gastar y te mostramos qué cupón te conviene.'}
    else{const mejor=vig.map(c=>[c,ahorro(c,m)]).filter(x=>x[1]>0).sort((a,b)=>b[1]-a[1])[0];
      calc.innerHTML=mejor?`Con ${pesos(m)}, el que más te ahorra es <b>${esc(mejor[0].codigo)}</b>: <b>${pesos(Math.round(mejor[1]))}</b> menos${/todo/i.test(mejor[0].aplica)?'':' (si tu producto entra en la categoría)'}.`:`Con ${pesos(m)} todavía no llegás al mínimo de ningún cupón de esta lista.`}
  }
}
function toast(t){const e=document.getElementById('toast');e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),1800)}
document.addEventListener('click',async e=>{
  const b=e.target.closest('[data-copiar]');
  if(b){
    const t=b.dataset.copiar;
    try{await navigator.clipboard.writeText(t);}catch{const r=document.createRange();r.selectNodeContents(b.previousElementSibling);const s=getSelection();s.removeAllRanges();s.addRange(r);try{document.execCommand('copy')}catch{}}
    b.textContent='¡Copiado!';b.classList.add('ok');toast(`Copiaste ${t}. Pegalo al pagar en Mercado Libre.`);
    setTimeout(()=>{b.textContent='Copiar';b.classList.remove('ok')},2200);return;
  }
  const ch=e.target.closest('.chip');
  if(ch){filtro=ch.dataset.f;document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===ch));pintar();}
});
document.getElementById('buscar')?.addEventListener('input',e=>{busca=e.target.value.trim().toLowerCase();pintar()});
document.getElementById('monto')?.addEventListener('input',()=>{if(orden==='destacados')orden='ahorro';const o=document.getElementById('orden');if(o)o.value=orden;pintar()});
document.getElementById('orden')?.addEventListener('change',e=>{orden=e.target.value;pintar()});

async function cargar(){
  try{
    const r=await fetch(base+'cupones.json?t='+Date.now(),{cache:'no-store'});
    if(!r.ok)throw 0;
    const j=await r.json();
    datos=j.cupones||[];
    const u=document.getElementById('upd');if(u&&j.actualizado)u.textContent='Actualizado '+fecha(j.actualizado);
    pintar();
  }catch{ /* queda lo que ya vino en el HTML */ }
  try{
    const r=await fetch(base+'productos.json?t='+Date.now(),{cache:'no-store'});
    if(!r.ok)return;const p=await r.json();
    for(const k of ['relampago','recomendados']){
      const el=document.getElementById(k);const items=(p[k]||[]).filter(x=>!x.vence||new Date(x.vence)>new Date());if(!el||!items.length)continue;
      el.innerHTML=items.map(x=>`<article class="prod">${x.imagen?`<img src="${esc(x.imagen)}" alt="${esc(x.nombre)}" loading="lazy" width="300" height="300">`:''}<span class="off">${esc(x.descuento||'')}</span><strong>${esc(x.nombre)}</strong><div><b>${x.precio?pesos(x.precio):''}</b> ${x.precio_antes?`<s>${pesos(x.precio_antes)}</s>`:''}</div>${x.nota?`<small>${esc(x.nota)}</small>`:''}${x.vence?`<small>Vale hasta ${esc(fecha(x.vence))}</small>`:''}<a class="btn ml" href="${esc(x.link||PERFIL)}" target="_blank" rel="sponsored noopener">Ver en Mercado Libre</a></article>`).join('');
    }
  }catch{}
}
cargar();
setInterval(cargar,15*60*1000);
}
