"""Gera as landings de nicho (/fitness e /eletro) a partir do index.html principal.

Mantém o mesmo visual da landing principal e troca só o que é do nicho:
título, textos, chamadas do painel, link do grupo e o evento Lead do Pixel.
Rode de novo sempre que o index.html principal mudar: python3 tools/gerar_nichos.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = (ROOT / "index.html").read_text(encoding="utf-8")
GRUPO_GERAL = "https://chat.whatsapp.com/DjnF4j95YLJFnu9bXHktWR"

NICHOS = {
    "fitness": {
        "link": "https://chat.whatsapp.com/BlFgow1UuXb3Bbt8rQlDZd",
        "title": "Grupo de ofertas fitness no WhatsApp · Garimpo das Promos",
        "desc": "Suplemento, tênis e roupa de treino com preço baixo, avisados no WhatsApp. Grupo grátis.",
        "badge": "SÓ OFERTAS <b>FIT</b>",
        "h1": "<em>Ofertas fitness</em><br>no seu WhatsApp",
        "slogan": "Whey, creatina, tênis e roupa de treino. A gente garimpa o preço baixo e avisa no grupo.",
        "cta": "ENTRAR NO GRUPO FIT GRÁTIS",
        "calls": [
            ("Creatina em", "promoção"),
            ("Whey com", "preço baixo"),
            ("Tênis de corrida em", "oferta"),
            ("Pré-treino em", "promoção"),
            ("Roupa de treino com", "desconto"),
            ("Smartwatch esportivo em", "oferta"),
        ],
        "itens": [
            ("💪", "Whey, creatina e suplementos"),
            ("👟", "Tênis de corrida e academia"),
            ("👕", "Roupas e acessórios de treino"),
        ],
    },
    "eletro": {
        "link": "https://chat.whatsapp.com/IBI2P5NQANj4vB0kQIEFrr",
        "title": "Grupo de ofertas de eletro no WhatsApp · Garimpo das Promos",
        "desc": "Ar-condicionado, TV e eletrodomésticos com preço baixo, avisados no WhatsApp. Grupo grátis.",
        "badge": "OFERTAS DE <b>ELETRO</b>",
        "h1": "<em>Ofertas de eletro</em><br>no seu WhatsApp",
        "slogan": "Ar-condicionado, climatizador, TV e eletrodomésticos. A gente garimpa o preço baixo e avisa no grupo.",
        "cta": "ENTRAR NO GRUPO ELETRO",
        "calls": [
            ("Ar-condicionado em", "promoção"),
            ("Smart TV com", "preço baixo"),
            ("Climatizador em", "oferta"),
            ("Ventilador em", "promoção"),
            ("Eletrodomésticos com", "desconto"),
        ],
        "itens": [
            ("❄️", "Ar-condicionado, climatizador e ventilador"),
            ("📺", "Smart TVs"),
            ("🏠", "Eletrodomésticos para casa"),
        ],
    },
}

ITENS_CSS = """
/* O QUE VOCÊ RECEBE (substitui o contador nas landings de nicho) */
.recebe{width:100%;max-width:330px;border-radius:18px;background:linear-gradient(180deg,#17151C,#0F0E13);
  border:1px solid rgba(255,194,26,.35);box-shadow:0 0 22px rgba(255,194,26,.12);padding:12px 14px;text-align:left}
.recebe .tlabel{text-align:center;margin-bottom:6px}
.recebe li{list-style:none;display:flex;align-items:center;gap:10px;font-weight:700;font-size:14px;padding:6px 2px;
  border-top:1px solid rgba(255,255,255,.06)}
.recebe li:first-of-type{border-top:0}
.recebe li span{flex:none;width:28px;text-align:center;font-size:18px}
@media (max-height:700px){.recebe li{font-size:13px;padding:4px 2px}}
"""


def troca(html, antigo, novo, nome):
    if antigo not in html:
        raise SystemExit(f"Trecho não encontrado no index.html: {nome}")
    return html.replace(antigo, novo)


def gera(nicho, cfg):
    h = BASE
    # caminhos absolutos (a página fica em /<nicho>/)
    h = h.replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')
    h = h.replace("url(assets/", "url(/assets/")
    h = troca(h, "<title>Grupo de ofertas no WhatsApp · Garimpo das Promos</title>", f"<title>{cfg['title']}</title>", "title")
    h = troca(h, 'content="A gente caça as melhores ofertas da internet, e você recebe no WhatsApp. Grupo grátis."',
              f'content="{cfg["desc"]}"', "description")
    h = troca(h, GRUPO_GERAL, cfg["link"], "link do grupo")  # troca os dois botões
    h = troca(h, 'PROMOS ATÉ <b>80% OFF</b>', cfg["badge"], "selo")
    h = troca(h, "<h1><em>Promoção de verdade</em><br>no seu WhatsApp</h1>", f"<h1>{cfg['h1']}</h1>", "h1")
    h = troca(h, "A gente caça as melhores ofertas da internet, e você recebe no WhatsApp.</p>", cfg["slogan"] + "</p>", "slogan")
    h = troca(h, "QUERO ENTRAR NO GRUPO GRÁTIS", cfg["cta"], "texto do botão")

    # contador de "próxima oferta" sai (o ritmo dos grupos de nicho é diferente) e entra a lista do que o grupo recebe
    ini = h.index('  <section class="timer"')
    fim = h.index("</section>", ini) + len("</section>")
    itens = "\n".join(f"      <li><span>{e}</span>{t}</li>" for e, t in cfg["itens"])
    h = h[:ini] + (
        '  <section class="recebe" aria-label="O que chega no grupo">\n'
        '    <div class="tlabel">📲 O QUE CHEGA NO GRUPO</div>\n'
        f'    <ul>\n{itens}\n    </ul>\n'
        '  </section>'
    ) + h[fim:]
    h = troca(h, "/* telas baixas (iPhone SE etc.) */", ITENS_CSS + "\n/* telas baixas (iPhone SE etc.) */", "css")

    ini = h.index("  /* Contador até o próximo envio")
    fim = h.index("  /* Painel de avisos e direitos */")
    h = h[:ini] + h[fim:]

    calls = ",\n".join(f'    ["{a}", "{b}", ""]' for a, b in cfg["calls"])
    ini = h.index("  var calls = [")
    fim = h.index("];", ini) + 2
    h = h[:ini] + "  var calls = [\n" + calls + "\n  ];" + h[fim:]

    # Lead com o nicho, para separar no Gerenciador de Eventos
    h = troca(h, 'window.fbq("track", "Lead", { content_name: id });',
              f'window.fbq("track", "Lead", {{ content_name: id, content_category: "{nicho}" }});', "lead")

    out = ROOT / nicho / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(h, encoding="utf-8")
    print("ok", out.relative_to(ROOT))


for n, c in NICHOS.items():
    gera(n, c)
