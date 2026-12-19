/* Blog · animações de entrada (mesmo ritmo da página inicial) e barra de leitura */
(function(){
  var calmo=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SEL='.serie .rotulo,.serie h1,.serie .quem,.lista .cab,.busca,.posts li,.vazio,'+
    '.art-topo .wrap>*,.artigo h2,.fluxo li,.formula,.tabela tbody tr,.conta>div,.ponte .card,.caixa,.fecho .wrap>*,.navpost a';
  var alvos=[].slice.call(document.querySelectorAll(SEL));
  // escalonamento: irmãos do mesmo grupo entram um após o outro
  alvos.forEach(function(e){
    var irmaos=[].filter.call(e.parentNode.children,function(x){return alvos.indexOf(x)>-1});
    var i=irmaos.indexOf(e);
    if(i>0)e.style.setProperty('--d',Math.min(i,6)*0.08+'s');
  });
  function mostra(e){e.classList.add('in')}
  if(calmo||!('IntersectionObserver' in window)){alvos.forEach(mostra)}
  else{
    var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){mostra(en.target);io.unobserve(en.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'});
    alvos.forEach(function(e){io.observe(e)});
  }
  // barra de progresso de leitura, só nos artigos
  var art=document.querySelector('.artigo'),topo=document.querySelector('.topo');
  if(art&&topo){
    var b=document.createElement('div');b.className='leitura';b.setAttribute('aria-hidden','true');topo.appendChild(b);
    var pend=false;
    function mede(){pend=false;var r=art.getBoundingClientRect(),h=window.innerHeight;
      var k=Math.min(Math.max((h*.35-r.top)/Math.max(r.height-h*.35,1),0),1);b.style.transform='scaleX('+k+')'}
    window.addEventListener('scroll',function(){if(!pend){pend=true;requestAnimationFrame(mede)}},{passive:true});
    window.addEventListener('resize',mede);mede();
  }
})();
