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
            <span class="tema t-{t}"><i></i>{TEMAS[t]}</span>
            <div><h3><a href="{escape(n['url'])}" rel="noopener" target="_blank">{escape(n['titulo'])}</a></h3>
            <p>{escape(n['resumo'])}</p></div>
            <span class="fonte">{escape(n['fonte'])}<span>{br(n['data'])}</span></span>
          </li>"""


def edicao(e):
    itens = "\n".join(noticia(n) for n in e["noticias"])
    corpo = (
        f'        <ul class="noticias">\n{itens}\n        </ul>'
        if e["noticias"]
        else '        <p class="vazio">Nenhuma notícia relevante desde a última edição.</p>'
    )
    titulo = escape(e.get("titulo") or f"Edição de {br(e['data'])}")
    periodo = f"<p>{escape(e['periodo'])}</p>" if e.get("periodo") else ""
    return f"""      <article class="edicao" id="e-{e['data']}">
        <header>
          <span class="dia tab"><small>Edição</small>{br(e['data'])[:5]}</span>
          <div><h2 class="cond">{titulo}</h2>{periodo}</div>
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
}
</script>"""

GEO = """    <div class="geo" aria-hidden="true">
      <svg viewBox="0 0 520 520" fill="none" stroke="#d9c8ea" stroke-opacity=".22" stroke-width="1.5">
        <rect x="40" y="40" width="140" height="140" rx="6"/><rect x="190" y="40" width="140" height="140" rx="6" fill="#17375e" fill-opacity=".45" stroke="none"/><rect x="340" y="40" width="140" height="140" rx="6"/>
        <rect x="40" y="190" width="140" height="140" rx="6"/><rect x="190" y="190" width="140" height="140" rx="6"/><rect x="340" y="190" width="140" height="140" rx="6" fill="#8e2f3a" fill-opacity=".35" stroke="none"/>
        <rect x="40" y="340" width="140" height="140" rx="6"/><rect x="190" y="340" width="140" height="140" rx="6"/><rect x="340" y="340" width="140" height="140" rx="6"/>
      </svg>
    </div>"""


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
        <li class="rota"><a href="https://rota.rodrigojeronimo.com.br/" target="_blank" rel="noopener" title="Rota (acesso restrito)">Rota <svg class="cad" viewBox="0 0 12 14" aria-hidden="true"><rect x="1.5" y="6" width="9" height="7" rx="1.6" fill="currentColor"/><path d="M3.6 6V4.2a2.4 2.4 0 0 1 4.8 0V6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></a></li>
      </ul>
    </nav>
  </div>
</header>

<main>
  <section class="serie">
{GEO}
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
    <img src="{rel}marca/rj-assinatura-escuro.svg" alt="Rodrigo Jeronimo" width="145" height="36">
    <span>© {date.today().year} Rodrigo Jeronimo · São Paulo, Brasil · <a href="{rel}blog/">Blog</a> · <a href="{rel}clipping/arquivo/">Arquivo do Clipping</a> · <a href="{rel}marca/">Manual da marca</a></span>
  </div>
</footer>
{SCRIPT}
</body>
</html>
"""


LEGENDA = '      <div class="legenda">' + "".join(
    f'<span class="chip {k}"><i></i>{v}</span>' for k, v in TEMAS.items()
) + "</div>"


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

    abertura = """      <span class="rotulo">Clipping · segundas, quartas e sextas</span>
      <h1 class="cond">O que mexeu com o turismo e o seguro viagem. <span class="voz">Em três linhas.</span></h1>
      <p>As notícias de seguro viagem, turismo e aviação, e as de economia e política que afetam a viagem. Título, resumo e o link para a matéria original.</p>
""" + LEGENDA
    miolo = (
        FILTROS
        + "\n\n"
        + "\n".join(edicao(e) for e in recentes)
        + f"""

      <p class="nota"><b>Como funciona.</b> Uma edição nova toda segunda, quarta e sexta, sempre no topo. A fonte principal é a PANROTAS, com notícias de outros veículos quando o assunto pede. Aqui ficam os últimos {JANELA_DIAS} dias.<br><a class="arq" href="arquivo/">Ver todas as edições no Arquivo</a></p>"""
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
    abertura_arq = f"""      <span class="rotulo">Clipping · arquivo</span>
      <h1 class="cond">Todas as edições. <span class="voz">Desde a estreia.</span></h1>
      <p>{len(eds)} {'edição' if len(eds) == 1 else 'edições'} e {total} {'notícia' if total == 1 else 'notícias'} de seguro viagem, turismo, aviação, economia e política. Busque por palavra ou filtre por tema.</p>
""" + LEGENDA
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
        + '\n\n      <p class="nota"><a class="arq" href="../">Voltar para as edições recentes</a></p>'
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
