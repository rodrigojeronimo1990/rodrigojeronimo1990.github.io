/* Brandbook: animações e ferramentas da página */
{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const calmo=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fmt=(v,d)=>v.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const reinicia=(e,c)=>{e.classList.remove(c);void e.getBoundingClientRect();e.classList.add(c)};
const marca=(grupo,b)=>grupo.forEach(x=>x.setAttribute('aria-pressed',x===b));

/* entrada: sobe 28px em 0,6s; irmãos entram com 90ms de diferença */
$$('.sobe').forEach(e=>{const i=[...e.parentNode.children].filter(x=>x.classList.contains('sobe')).indexOf(e);if(i>0)e.style.setProperty('--d',Math.min(i,5)*.09+'s')});
if(calmo||!('IntersectionObserver' in window))$$('.sobe').forEach(e=>e.classList.add('in'));
else{
  const io=new IntersectionObserver(es=>es.forEach(n=>{if(!n.isIntersecting)return;n.target.classList.add('in');io.unobserve(n.target);
    const d=n.target.querySelector('.demo');if(d)setTimeout(()=>demo(d),500)}),{threshold:.12,rootMargin:'0px 0px -6% 0px'});
  $$('.sobe').forEach(e=>io.observe(e));
}

/* abertura */
const cons=$('#construcao');
if(!calmo)cons.classList.add('toca');else $('.rever').hidden=true;
$('.rever').onclick=()=>reinicia(cons,'toca');

/* demonstrações de movimento */
let vez=0;
function conta(el){const alvo=1234.5,minha=++vez;let t0;const passo=t=>{if(minha!==vez)return;t0??=t;const k=Math.min((t-t0)/1300,1);el.textContent=fmt(alvo*(1-(1-k)**3),1);if(k<1)requestAnimationFrame(passo)};requestAnimationFrame(passo)}
function demo(d){if(calmo)return;if(d.dataset.demo==='conta')conta($('#d-num'));else reinicia(d,'vai')}
$$('.demo').forEach(d=>{const b=d.nextElementSibling;b.hidden=calmo;d.onclick=b.onclick=()=>demo(d)});

/* capítulos, progresso e a cena da ideia seguem a rolagem */
const links=$$('.caps a'),secs=links.map(a=>$(a.getAttribute('href'))),lista=$('.caps ol'),cena=$('#ideia');
const f={az:$('.f-az'),vi:$('.f-vi'),ro:$('.f-ro'),le:$('.f-le'),po:$('.f-po'),si:$('.legs .sin')};
const faixa=(p,a,b)=>Math.min(Math.max((p-a)/(b-a),0),1),suave=k=>1-(1-k)**3;
let atual=-1,pend=false;
function cenaEm(p){
  const cel=innerWidth<=640;$('#fusao').setAttribute('viewBox',cel?'-50 0 200 116':'-130 0 360 116');
  const x=(cel?50:130)*(1-suave(faixa(p,.28,.6)));
  f.az.setAttribute('transform',`translate(${-x} 0)`);f.vi.setAttribute('transform',`translate(${x} 0)`);
  f.vi.style.opacity=1-.5*faixa(p,.45,.6);
  f.ro.style.opacity=faixa(p,.56,.68);f.si.style.opacity=.25+.75*faixa(p,.56,.68);
  f.le.style.opacity=faixa(p,.68,.78);f.po.setAttribute('transform',`translate(0 ${-10*(1-suave(faixa(p,.78,.88)))})`);
}
function rola(){
  pend=false;const h=innerHeight,doc=document.documentElement;
  $('.prog').style.transform=`scaleX(${Math.min(scrollY/Math.max(doc.scrollHeight-h,1),1)})`;
  let i=-1;secs.forEach((s,n)=>{if(s.getBoundingClientRect().top<h*.4)i=n});
  if(i!==atual){atual=i;links.forEach((a,n)=>n===i?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
    if(i>=0)lista.scrollTo({left:links[i].offsetLeft-lista.offsetLeft-lista.clientWidth/2+links[i].offsetWidth/2,behavior:calmo?'auto':'smooth'})}
  if(!calmo){/* 0 quando o palco ocupa a tela inteira, 1 quando ele se solta */
    const r=cena.getBoundingClientRect(),q=cena.firstElementChild;cenaEm(faixa(52-r.top,0,Math.max(r.height-q.offsetHeight,1)))}
}
addEventListener('scroll',()=>{if(!pend){pend=true;requestAnimationFrame(rola)}},{passive:true});
addEventListener('resize',rola);
if(calmo)cenaEm(1);rola();

/* desenho técnico */
const abasM=$$('.oficina .abas button');
abasM.forEach(b=>b.onclick=()=>{marca(abasM,b);$('#tecnico').dataset.modo=b.dataset.modo;$$('.exp').forEach(e=>e.hidden=e.dataset.exp!==b.dataset.modo)});

/* tamanho mínimo */
const lg=$('#larg'),li=$('#larg-i');
function tamanho(){
  const v=+lg.value,[a,t]=v>=270?['rj-assinatura-claro.svg','<b>Assinatura completa.</b> Ideal a partir de 270 px na tela ou 60 mm no papel.']
    :v>=120?['rj-assinatura-curta-claro.svg','<b>Assinatura curta.</b> De 120 a 269 px na tela, ou a partir de 25 mm no papel.']
    :v>=24?['rj-monograma-claro.svg','<b>Só o monograma.</b> De 24 a 119 px na tela, ou a partir de 8 mm no papel.']
    :['favicon-32.png','<b>Favicon.</b> Abaixo de 24 px, só na aba do navegador e nunca menor que 16 px.'];
  $('#larg-o').textContent=v+' px';$('#larg-v').innerHTML=t;
  if(li.dataset.atual!==a){li.dataset.atual=a;li.src=a}
  li.style.width=v+'px';
}
lg.oninput=tamanho;tamanho();

/* cores */
const cores=[
  ['Branco e papel','#f4f2f6',52,'Fundo e respiro'],['Berinjela','#3a1f4d',26,'Títulos, fundos, célula'],
  ['Azul técnico','#17375e',8,'Números, datas, medida'],['Vinho humano','#8e2f3a',6,'Voz, relações, destaque'],['Tinta','#18141f',5,'Texto corrido'],
  ['Lilás','#d9c8ea',3,'Apoio sobre berinjela'],['Azul claro','#a9c6e8',3,'Técnico no escuro'],['Coral claro','#f0b4bc',3,'Humano no escuro']];
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const cmyk=h=>{const c=rgb(h).map(v=>v/255),k=1-Math.max(...c);return [...c.map(v=>Math.round((1-v-k)/(1-k)*100)),Math.round(k*100)].join(' ')};
const lum=h=>rgb(h).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
const contraste=(a,b)=>{const [x,y]=[lum(a),lum(b)].sort((m,n)=>n-m);return (x+.05)/(y+.05)};
$('#faixas').innerHTML=cores.map(([n,h,p,u])=>`<button type="button" data-h="${h}" aria-label="Copiar ${n}, ${h}" style="--p:${p};background:${h};color:${contraste(h,'#ffffff')>4.5?'#fff':'#18141f'}"><b>${n}</b><small>${u}<br>HEX ${h.toUpperCase()}<br>RGB ${rgb(h).join(' ')}<br>CMYK ${cmyk(h)}</small></button>`).join('');
let ta;const avisa=t=>{const a=$('#aviso');a.textContent=t;a.classList.add('on');clearTimeout(ta);ta=setTimeout(()=>a.classList.remove('on'),1800)};
$$('#faixas button').forEach(b=>b.onclick=async()=>{const h=b.dataset.h.toUpperCase();try{await navigator.clipboard.writeText(h);avisa(h+' copiado')}catch{avisa('Código: '+h)}});
const paleta=[['Branco','#ffffff'],...cores.map(c=>[c[0]==='Branco e papel'?'Papel':c[0],c[1]])];
let lt='#f0b4bc',lf='#3a1f4d';
function lab(){
  const r=contraste(lt,lf),R=$('#lab-res');R.style.background=lf;R.style.color=lt;
  const n=$('#lab-r');n.textContent=fmt(Math.floor(r*10)/10,1)+':1';n.className='cond tab'+(r<4.5?' ruim':'');
  $('#lab-v').textContent=r>=7?'Ótimo para qualquer texto':r>=4.5?'Aprovado para texto':r>=3?'Só para títulos grandes':'Não usar para texto';
}
for(const [id,cor] of [['#lab-t',()=>lt],['#lab-f',()=>lf]]){
  $(id).innerHTML=paleta.map(([n,h])=>`<button type="button" data-h="${h}" aria-label="${n}" title="${n}" aria-pressed="${h===cor()}" style="background:${h}"></button>`).join('');
  const bs=$$(id+' button');bs.forEach(b=>b.onclick=()=>{marca(bs,b);id==='#lab-t'?lt=b.dataset.h:lf=b.dataset.h;lab()});
}
lab();

/* testador de título */
for(const k of ['tec','hum']){const i=$('#t-'+k),liga=()=>$('#o-'+k).textContent=i.value;i.oninput=liga;liga()}

/* voz */
const textos=[
  ['Profissional apaixonado por dados, com foco em resultados e soluções inovadoras para o mercado.','Decido preço de produtos de turismo. Com dado, risco e conversa com quem vende.','Troca adjetivo por ofício: diz o que eu faço, com o quê e com quem.'],
  ['A elasticidade-preço da demanda é um conceito fundamental para a maximização de receitas.','Subi o preço e a venda não caiu. O que isso diz sobre o cliente?','Começa pela cena que o leitor já viveu. O conceito vem depois.'],
  ['Segue em anexo a tabela para sua análise e considerações, conforme alinhado.','A tabela nova está anexada. Mudaram três faixas de idade. Preciso do seu ok até sexta.','Diz o que mudou, o que eu preciso e até quando.']];
const abasV=$$('.reescrita .abas button');
const voz=b=>{marca(abasV,b);const t=textos[b.dataset.v];$('#v-a').textContent=t[0];$('#v-d').textContent=t[1];$('#v-p').textContent=t[2]};
abasV.forEach(b=>b.onclick=()=>voz(b));voz(abasV[0]);

/* rótulos das barras e cartão */
$$('.barras>div').forEach(d=>d.style.setProperty('--k',`calc(${parseFloat(d.style.getPropertyValue('--w'))/100} + .015)`));
$('.cartao').onclick=e=>e.currentTarget.classList.toggle('virou');
}
