#!/usr/bin/env python3
"""Gera as páginas do Clipping a partir de clipping/edicoes.json.

- clipping/index.html: edições dos últimos 90 dias (mais recente no topo)
- clipping/arquivo/index.html: todas as edições, com busca e filtros

Uso: python3 scripts/clipping.py [AAAA-MM-DD]   (data de referência; padrão: hoje em São Paulo)
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "clipping" / "edicoes.json"
JANELA_DIAS = 90

TEMAS = {
    "seg": "Seguro viagem",
    "avi": "Aviação",
    "tur": "Turismo",
    "eco": "Economia e política",
}


def br(d):
    return f"{d[8:10]}/{d[5:7]}/{d[0:4]}"


def noticia(n):
    t = n["tema"]
    return f"""          <li data-t="{t}">
            <div class="meta"><span class="tema t-{t}"><i></i>{TEMAS[t]}</span><span class="fonte">{escape(n['fonte'])} · {br(n['data'])}</span></div>
            <h3><a href="{escape(n['url'])}" rel="noopener" target="_blank">{escape(n['titulo'])}</a></h3>
            <p>{escape(n['resumo'])}</p>
          </li>"""


def edicao(e):
    itens = "\n".join(noticia(n) for n in e["noticias"])
    corpo = (
        f'        <ul class="noticias">\n{itens}\n        </ul>'
        if e["noticias"]
        else '        <p class="vazio">Nenhuma notícia relevante desde a última edição.</p>'
    )
    titulo = escape(e.get("titulo") or f"Edição de {br(e['data'])}")
    q = len(e["noticias"])
    conta = "sem notícias novas" if not q else f"{q} {'notícia' if q == 1 else 'notícias'}"
    periodo = f"{escape(e['periodo'])} · {conta}" if e.get("periodo") else conta.capitalize()
    return f"""      <article class="edicao" id="e-{e['data']}">
        <header>
          <h2 class="cond">{titulo}</h2>
          <p>{periodo}</p>
        </header>
{corpo}
      </article>"""


FILTROS = """      <div class="filtros" role="group" aria-label="Filtrar por tema" hidden>
        <button type="button" data-f="" aria-pressed="true">Todas</button>
""" + "".join(
    f'        <button type="button" data-f="{k}" aria-pressed="false">{v}</button>\n'
    for k, v in TEMAS.items()
) + "      </div>"

SCRIPT = """<script>
{
  const box=document.querySelector('.filtros'), q=document.getElementById('q');
  const bts=[...box.querySelectorAll('button')], eds=[...document.querySelectorAll('.edicao')];
  const norm=t=>t.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
  let f='';
  box.hidden=false;
  const aplica=()=>{
    const termos=q?norm(q.value).split(/\\s+/).filter(Boolean):[];
    bts.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.f===f)));
    eds.forEach(ed=>{
      const lis=ed.querySelectorAll('.noticias li');
      if(!lis.length){ed.hidden=!!(f||termos.length);return;}
      let n=0;
      lis.forEach(li=>{const txt=norm(li.textContent);const ok=(!f||li.dataset.t===f)&&termos.every(t=>txt.includes(t));li.hidden=!ok;if(ok)n++;});
      ed.hidden=!n;
    });
  };
  bts.forEach(b=>b.addEventListener('click',()=>{f=b.dataset.f;aplica();}));
  if(q){q.closest('.busca').hidden=false;q.addEventListener('input',aplica);}

  /* animações de entrada, no padrão da página inicial */
  const calmo=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const alvos=document.querySelectorAll('.abre h1,.abre .quem,.filtros,.busca,.indice,.edicao>header,.noticias li,.vazio,.nota');
  if(calmo||!('IntersectionObserver' in window)){alvos.forEach(e=>e.classList.add('in'));}
  else{
    let fila=0,zera;
    const io=new IntersectionObserver(es=>{es.forEach(en=>{
      if(!en.isIntersecting)return;
      const e=en.target;
      e.style.setProperty('--d',Math.min(fila++,5)*0.08+'s');
      clearTimeout(zera);zera=setTimeout(()=>{fila=0},120);
      e.classList.add('in');io.unobserve(e);
    })},{threshold:.15,rootMargin:'0px 0px -6% 0px'});
    alvos.forEach(e=>io.observe(e));
    /* contagem do número de notícias de cada edição */
    const conta=el=>{const m=el.textContent.match(/(\\d+) not/);if(!m)return;const txt=el.textContent,alvo=+m[1];let t0;
      const passo=t=>{t0=t0||t;const k=Math.min((t-t0)/900,1),v=Math.round(alvo*(1-Math.pow(1-k,3)));
        el.textContent=txt.replace(m[0],v+' not');if(k<1)requestAnimationFrame(passo);else el.textContent=txt};
      requestAnimationFrame(passo)};
    const io2=new IntersectionObserver(es=>{es.forEach(en=>{if(en.isIntersecting){conta(en.target);io2.unobserve(en.target)}})},{threshold:1});
    document.querySelectorAll('.edicao>header p').forEach(p=>io2.observe(p));
  }
  /* ao filtrar, as notícias que ficam aparecem de novo em cascata suave */
  bts.forEach(b=>b.addEventListener('click',()=>{if(calmo)return;let i=0;
    document.querySelectorAll('.noticias li:not([hidden])').forEach(li=>{li.animate([{opacity:0,transform:'translateY(10px)'},{opacity:1,transform:'none'}],{duration:350,delay:Math.min(i++,8)*40,easing:'cubic-bezier(.4,0,.2,1)',fill:'backwards'})});}));
}
</script>"""

def pagina(rel, titulo, canonical, descricao, abertura, miolo):
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
<meta name="theme-color" content="#3a1f4d">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://rodrigojeronimo.com.br/marca/icone-512.png">
<link rel="icon" href="{rel}marca/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{rel}marca/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{rel}marca/apple-touch-icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=Newsreader:ital,opsz,wght@1,6..72,400..500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}blog/blog.css">
<link rel="stylesheet" href="{rel}clipping/clipping.css">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
<header class="topo">
  <div class="wrap">
    <a class="marca" href="{rel}" aria-label="Rodrigo Jeronimo, início"><picture><source media="(max-width:640px)" srcset="{rel}marca/rj-monograma-claro.svg"><img src="{rel}marca/rj-assinatura-claro.svg" alt="Rodrigo Jeronimo" width="177" height="44"></picture></a>
    <nav aria-label="Principal">
      <ul>
        <li class="opc"><a href="{rel}">Início</a></li>
        <li><a href="{rel}blog/">Blog</a></li>
        <li><a href="{rel}clipping/" aria-current="page">Clipping</a></li>
        <li class="opc"><a href="{rel}#contato">Contato</a></li>
        <li class="viatica"><a href="https://viatica.com.br/" target="_blank" rel="noopener" title="Viática (acesso restrito)">Viática <svg class="cad" viewBox="0 0 12 14" aria-hidden="true"><rect x="1.5" y="6" width="9" height="7" rx="1.6" fill="currentColor"/><path d="M3.6 6V4.2a2.4 2.4 0 0 1 4.8 0V6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></a></li>
      </ul>
    </nav>
  </div>
</header>

<main>
  <section class="abre">
    <div class="wrap">
{abertura}
    </div>
  </section>

  <section class="lista">
    <div class="wrap">
{miolo}
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <img src="{rel}marca/rj-assinatura-claro.svg" alt="Rodrigo Jeronimo" width="145" height="36">
    <span>© {date.today().year} Rodrigo Jeronimo · São Paulo, Brasil · <a href="{rel}blog/">Blog</a> · <a href="{rel}clipping/arquivo/">Arquivo do Clipping</a> · <a href="{rel}marca/">Manual da marca</a></span>
  </div>
</footer>
{SCRIPT}
</body>
</html>
"""


def main():
    if len(sys.argv) > 1:
        hoje = date.fromisoformat(sys.argv[1])
    else:
        hoje = datetime.now(timezone(timedelta(hours=-3))).date()
    eds = json.loads(DADOS.read_text(encoding="utf-8"))
    for e in eds:
        for n in e["noticias"]:
            assert n["tema"] in TEMAS, f"tema inválido: {n['tema']}"
            n["resumo"] = " ".join(n["resumo"].split())
        e["noticias"].sort(key=lambda n: n["data"], reverse=True)
    eds.sort(key=lambda e: e["data"], reverse=True)
    corte = (hoje - timedelta(days=JANELA_DIAS)).isoformat()
    recentes = [e for e in eds if e["data"] >= corte] or eds[:1]

    abertura = """      <h1 class="cond">O que mexeu com o mercado. <span class="voz">Em três linhas.</span></h1>
      <div class="quem">
        <p class="nome">Clipping</p>
        <p class="papel">Seguro viagem, turismo e aviação · segundas, quartas e sextas</p>
        <p class="txt">As notícias do setor e as de economia e política que afetam a viagem, com título, resumo e o link para a matéria original. A fonte principal é a PANROTAS.</p>
        <div class="acao"><a class="botao" href="arquivo/">Ver todas as edições</a></div>
      </div>"""
    miolo = (
        FILTROS
        + "\n\n"
        + "\n".join(edicao(e) for e in recentes)
        + f"""

      <p class="nota">Aqui ficam as edições dos últimos {JANELA_DIAS} dias. As anteriores estão no <a href="arquivo/">arquivo</a>.</p>"""
    )
    (RAIZ / "clipping" / "index.html").write_text(
        pagina(
            "../",
            "Clipping · Seguro viagem, turismo e aviação · Rodrigo Jeronimo",
            "https://rodrigojeronimo.com.br/clipping/",
            "Clipping toda segunda, quarta e sexta com as notícias de seguro viagem, turismo, aviação, economia e política que afetam a viagem.",
            abertura,
            miolo,
        ),
        encoding="utf-8",
    )

    total = sum(len(e["noticias"]) for e in eds)
    abertura_arq = f"""      <h1 class="cond">Todas as edições. <span class="voz">Desde a estreia.</span></h1>
      <div class="quem">
        <p class="nome">Arquivo do Clipping</p>
        <p class="papel">{len(eds)} {'edição' if len(eds) == 1 else 'edições'} · {total} {'notícia' if total == 1 else 'notícias'}</p>
        <p class="txt">Seguro viagem, turismo, aviação, economia e política. Busque por palavra ou filtre por tema.</p>
        <div class="acao"><a class="botao" href="../">Ver as edições recentes</a></div>
      </div>"""
    indice = '      <nav class="indice" aria-label="Edições">' + " · ".join(
        f'<a href="#e-{e["data"]}">{br(e["data"])}</a>' for e in eds
    ) + "</nav>"
    busca = """      <div class="busca" role="search" hidden>
        <label for="q">Buscar no arquivo</label>
        <input id="q" type="search" placeholder="Ex.: Susep, easyJet, câmbio" autocomplete="off">
      </div>"""
    miolo_arq = (
        busca + "\n" + FILTROS + "\n" + indice + "\n\n"
        + "\n".join(edicao(e) for e in eds)
        
    )
    (RAIZ / "clipping" / "arquivo").mkdir(exist_ok=True)
    (RAIZ / "clipping" / "arquivo" / "index.html").write_text(
        pagina(
            "../../",
            "Arquivo do Clipping · Rodrigo Jeronimo",
            "https://rodrigojeronimo.com.br/clipping/arquivo/",
            "Todas as edições do Clipping de seguro viagem, turismo e aviação.",
            abertura_arq,
            miolo_arq,
        ),
        encoding="utf-8",
    )
    print(f"ok: {len(recentes)} edição(ões) na página principal, {len(eds)} no arquivo")


if __name__ == "__main__":
    main()
