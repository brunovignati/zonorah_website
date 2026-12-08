#!/usr/bin/env python3
"""Genera el sitio de Zonorah: 6 páginas en 3 idiomas, una URL por tema e idioma.

    python3 build/build.py

El DISEÑO es el de la portada original: `build/plantilla.html` (su CSS, sus animaciones GSAP, su
estructura y sus clases, intactos). Este script solo cambia el TEXTO y lo que hace falta para el SEO.
Cada reemplazo comprueba que el fragmento original existe, así que si la plantilla cambia falla en
voz alta en vez de dejar texto colado. Las páginas se arman con las secciones de la plantilla.

Páginas (ver `content.PAGINAS` y `content.SLUGS`):
    /  /research/  /reports/  /privacy/            (inglés)
    /es/  /es/metodo/  /es/investigacion/  /es/datos-abiertos/  …    (español)
    /id/  /id/metode/  /id/riset/  /id/data/  …                      (indonesio)
más 404.html, sitemap.xml, robots.txt, llms.txt y llms-full.txt.

No hay traducción en el navegador: cada página trae su idioma ya puesto. Solo biblioteca estándar.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from content import (COBRO_ACTIVO, CITA, EMAIL, ENLACE_FILA, FILAS, LAB_URL, LANGS, LOCALES, NOMBRES, PAGINAS,  # noqa: E402
                     SECTORES, SITE, UPDATED, comprobar, ruta, textos)

from faq import FAQ, FAQ_PAGINAS, TITULO as FAQ_TITULO  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PUBLIC = RAIZ / "public"
PLANTILLA = (Path(__file__).parent / "plantilla.html").read_text(encoding="utf-8")
e = html.escape
MESES = {
    "en": "January February March April May June July August September October November December".split(),
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
    "id": "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split(),
}


def fecha_larga(lang: str) -> str:
    a, m, d = UPDATED.split("-")
    mes = MESES[lang][int(m) - 1]
    return f"{int(d)} de {mes} de {a}" if lang == "es" else f"{int(d)} {mes} {a}"


def url(lang: str, pg: str) -> str:
    return SITE + ruta(lang, pg)


class Plantilla:
    """La plantilla original con reemplazos que comprueban que el original existe."""

    def __init__(self, s: str):
        self.s = s

    def rp(self, old: str, new: str, n: int | None = None):
        c = self.s.count(old)
        if c == 0 or (n is not None and c != n):
            raise SystemExit(f"[plantilla] se esperaba {n or '≥1'} vez «{old[:80]}» y hay {c}")
        self.s = self.s.replace(old, new)

    def re_sub(self, patron: str, nuevo, n: int | None = None, flags=re.S):
        res, c = re.subn(patron, nuevo, self.s, flags=flags)
        if c == 0 or (n is not None and c != n):
            raise SystemExit(f"[plantilla] patrón {patron[:70]!r}: se esperaba {n or '≥1'} y hay {c}")
        self.s = res


# ---------------------------------------------------------------- cabecera del documento
def head_nuevo(lang: str, pg: str, x: dict) -> str:
    titulo, desc = x[f"t_{pg}"], x[f"d_{pg}"]
    alt = "\n".join(f'<meta property="og:locale:alternate" content="{LOCALES[o]}">' for o in LANGS if o != lang)
    hreflang = "".join(f'<link rel="alternate" hreflang="{o}" href="{url(o, pg)}">\n' for o in LANGS)
    org = {"@type": ["Organization", "ResearchOrganization"], "@id": SITE + "/#org", "name": "Zonorah",
           "alternateName": "Zonorah Media Neuroscience Lab", "url": SITE + "/", "email": EMAIL,
           "description": x["d_home"],
           "logo": {"@type": "ImageObject", "url": SITE + "/logo.png", "width": 512, "height": 512},
           "image": SITE + "/og.png",
           "knowsAbout": ["media monitoring", "content analysis", "speech transcription",
                          "media framing", "open media data"]}
    web = {"@type": "WebSite", "@id": SITE + "/#web", "url": SITE + "/", "name": "Zonorah",
           "inLanguage": list(LANGS), "publisher": {"@id": SITE + "/#org"}}
    page = {"@type": "WebPage", "@id": url(lang, pg) + "#page", "url": url(lang, pg), "name": titulo,
            "description": desc, "inLanguage": lang, "isPartOf": {"@id": SITE + "/#web"},
            "about": {"@id": SITE + "/#org"}, "dateModified": UPDATED, "datePublished": "2026-11-23",
            "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "/og.png", "width": 1200, "height": 630}}
    grafo = [org, web, page]
    if pg != "home":
        page["breadcrumb"] = {"@id": url(lang, pg) + "#crumbs"}
        grafo.append({"@type": "BreadcrumbList", "@id": url(lang, pg) + "#crumbs", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": x["pg_home"], "item": url(lang, "home")},
            {"@type": "ListItem", "position": 2, "name": x[f"pg_{pg}"], "item": url(lang, pg)}]})
    if False and pg in FAQ_PAGINAS:   # Reports ya no muestra preguntas: no se declaran en los datos estructurados
        grafo.append({"@type": "FAQPage", "@id": url(lang, pg) + "#faq", "inLanguage": lang, "isPartOf": {"@id": url(lang, pg) + "#page"},
                      "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[lang]]})
    if False and pg == "studies":   # los PDF ahora se piden con el formulario: no se listan como enlaces directos
        idx = {"en": 2, "es": 3, "id": 4}[lang]
        grafo.append({"@type": "ItemList", "@id": url(lang, pg) + "#informes", "name": x["pg_studies"],
                      "numberOfItems": len(SECTORES), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "Report", "name": f"Zonorah: {sec[idx - 1]}", "inLanguage": "es",
                "url": f"{SITE}/platform/informes/{sec[0]}", "datePublished": "2026-09-30",
                "dateModified": UPDATED, "publisher": {"@id": SITE + "/#org"}, "encodingFormat": "application/pdf",
                "about": sec[idx - 1], "isAccessibleForFree": True}}
            for i, sec in enumerate(SECTORES)]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, indent=1)
    return f"""<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{url(lang, pg)}">
{hreflang}<link rel="alternate" hreflang="x-default" href="{url("en", pg)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zonorah">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(lang, pg)}">
<meta property="og:locale" content="{LOCALES[lang]}">
{alt}
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(x["og_title"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(titulo)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/og.png">
<meta name="theme-color" content="#0b1f00">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">
{ld}
</script>"""


def script_idioma(lang: str, x: dict) -> str:
    """Sustituye al traductor del navegador: fija el idioma, da `zt` al script de la cuenta y
    guarda la cookie `zonorah_lang`, que es la que lee la app de datos."""
    d = {"Salir": x["n_logout"], "Iniciar sesión / Registrarse": x["n_login"], " · ir al chat": x["n_tochat"]}
    return ("<script>\nwindow.ZLANG=" + json.dumps(lang) + ";\n(function(){var T=" + json.dumps(d, ensure_ascii=False)
            + ";window.zt=function(s){return Object.prototype.hasOwnProperty.call(T,s)?T[s]:s};\n"
            "try{document.cookie=\"zonorah_lang=" + lang + "; path=/; max-age=31536000; SameSite=Lax\"}catch(e){}})();\n</script>")


# ---------------------------------------------------------------- piezas que se arman por página
def filas(lang: str, x: dict, pg: str) -> str:
    """Las filas (`.caso`) de la plantilla original: etiqueta, título y texto, y una línea pequeña."""
    out = []
    for pre in FILAS[pg]:
        tag, h, txt, ex = x[pre + "m"], x[pre + "h"], x[pre + "p"], x.get(pre + "x", "")
        enlace = ENLACE_FILA.get(pre)
        if enlace:
            href = ruta(lang, enlace)
            h_html = f'<a href="{href}">{e(h)}</a>'
            ex_html = f'<span class="ex"><a href="{href}">{e(ex)}</a></span>' if ex else ""
        else:
            h_html = e(h)
            if pre == "rr3":
                ex_html = f'<span class="ex"><a href="{LAB_URL}" target="_blank" rel="noopener noreferrer">{e(ex)}</a></span>'
            else:
                ex_html = f'<span class="ex">{e(ex)}</span>' if ex else ""
        out.append(f'<article class="caso" data-cursor="Ver">\n          <span class="mono">{e(tag)}</span>\n'
                   f'          <h3>{h_html}</h3>\n          <div><p>{e(txt)}</p>{ex_html}</div>\n        </article>')
    return "\n        ".join(out)


def seccion_filas(titulo: str, lead: str, cuerpo: str, h1: bool) -> str:
    """Una sección `casos` de la plantilla (encabezado + filas) con el título que se pida."""
    t = "h1" if h1 else "h2"
    # El título de arriba de una página interior ya está a la vista al cargar y el efecto de líneas
    # (SplitText + ScrollTrigger) no se dispara solo ahí: usa el de aparición, que sí. Los demás títulos
    # siguen con el efecto original, que se activa con el scroll.
    efecto = "data-reveal" if h1 else "data-split"
    return (f'<section class="casos is-light" id="casos" data-theme="light" data-sec="04" aria-labelledby="casosTitle">\n'
            f'    <div class="container">\n      <div class="sec-head">\n'
            f'        <{t} class="display h-xl" id="casosTitle" {efecto}>{e(titulo)}</{t}>\n'
            f'        <p class="lead" data-reveal>{e(lead)}</p>\n      </div>\n'
            f'      <div class="casos-list" data-stagger>\n        {cuerpo}\n      </div>\n    </div>\n  </section>')


def seccion_laboratorio(lang: str, x: dict, app) -> str:
    """Neuroscience Lab: portada partida con objeto central (globo), cifras y tarjetas, en la línea de primesec.ai."""
    tot = json.loads((Path(__file__).parent / "totales.json").read_text())
    fmt = lambda n: f"{n:,}".replace(",", "." if lang != "en" else ",")  # noqa: E731
    primera = x["research_lead"].split(". ")[0].rstrip(".") + "."
    tarjetas = []
    for n, pre in enumerate(FILAS["research"], 1):
        tag, h, txt, ex = x[pre + "m"], x[pre + "h"], x[pre + "p"], x.get(pre + "x", "")
        pie = (f'<a class="rs-more" href="{LAB_URL}" target="_blank" rel="noopener noreferrer">{e(ex)}</a>' if pre == "rr3" and ex
               else (f'<span class="rs-more">{e(ex)}</span>' if ex else ""))
        tarjetas.append(f'<article class="rs-card" data-reveal><i class="rs-plus" aria-hidden="true"></i><span class="rs-n">{n:02d}</span>'
                        f'<span class="mono rs-tag">{e(tag)}</span><h3>{e(h)}</h3><p>{e(txt)}</p>{pie}</article>')
    fuentes = "".join(f'<span class="mono">{e(f)}</span>' for f in x["fuentes"].split(" · ")[:6]) * 3
    flecha = '<svg aria-hidden="true"><use href="#i-arrow"/></svg>'
    grid = ('<svg class="rs-grid" viewBox="0 0 1400 800" preserveAspectRatio="none" aria-hidden="true">'
            '<g stroke="rgba(238,243,232,.13)" stroke-width="1" fill="none" vector-effect="non-scaling-stroke">'
            '<path d="M0 470H1400M0 640H1400M190 0V800M1210 120V800M190 470L0 700M190 470L420 640M1210 470L1400 330M1210 470L980 640"/></g>'
            '<g stroke="rgba(159,232,112,.55)" stroke-width="1.2"><path d="M190 462v16M182 470h16M1210 462v16M1202 470h16M700 632v16M692 640h16"/></g></svg>')
    return (
        '<section class="rs-hero is-dark" data-theme="dark" data-sec="01" aria-labelledby="rsTitle">\n'
        f'  {grid}\n  <canvas id="rsGlobe" class="rs-globe" role="img" aria-label="Rotating globe of radio, TV and streaming stations"></canvas>\n'
        '  <div class="container rs-top">\n    <div class="rs-left">\n'
        f'      <h1 class="display rs-h1" id="rsTitle" data-reveal>{e(x["pg_research"])}.</h1>\n'
        f'      <p class="rs-lead" data-reveal>{e(primera)}</p>\n'
        f'      <a class="btn btn-lime magnetic" href="{app("/platform/")}" data-cursor="Ir" data-reveal>{e(x["hero_cta1"])}{flecha}</a>\n    </div>\n'
        f'    <p class="rs-right display" data-reveal>{e(x["rs_right"])}</p>\n  </div>\n'
        f'  <div class="logos rs-logos" aria-hidden="true"><div class="logos-track">{fuentes}</div></div>\n'
        '  <script defer src="/map/globe.js"></script><script defer src="/map/lab.js"></script>\n</section>\n'
        '<section class="rs-stats is-dark" data-theme="dark" data-sec="02" aria-label="Figures"><div class="container rs-stats-in">'
        f'<div class="rs-stat"><b data-n="{tot["r"]}">{fmt(tot["r"])}</b><span>{e(x["rs_s1"])}</span></div>'
        f'<div class="rs-stat"><b data-n="{tot["t"]}">{fmt(tot["t"])}</b><span>{e(x["rs_s2"])}</span></div>'
        f'<div class="rs-stat"><b data-n="{tot["c"]}">{fmt(tot["c"])}</b><span>{e(x["rs_s3"])}</span></div></div></section>\n'
        '<section class="rs-cards is-dark" data-theme="dark" data-sec="03" aria-labelledby="rsH"><div class="container">'
        f'<div class="rs-head"><p class="mono rs-kick">{e(x["pg_research"])}</p><h2 class="display" id="rsH" data-reveal>{e(x["rs_h"])}</h2>'
        f'<p class="rs-sub" data-reveal>{e(x["research_lead"])}</p></div><div class="rs-grid-cards">{"".join(tarjetas)}</div></div></section>')



def seccion_faq(lang: str) -> str:
    """Preguntas frecuentes visibles (el marcado FAQPage de `head_nuevo` repite exactamente este texto)."""
    cuerpo = "\n        ".join(
        f'<article class="caso">\n          <span class="mono">{i:02d}</span>\n          <h3>{e(q)}</h3>\n          <div><p>{e(a)}</p></div>\n        </article>'
        for i, (q, a) in enumerate(FAQ[lang], 1))
    return (f'<section class="casos is-light" id="faq-lista" data-theme="light" aria-labelledby="faqListaTitle">\n'
            f'    <div class="container">\n      <div class="sec-head">\n'
            f'        <h2 class="display h-xl" id="faqListaTitle" data-reveal>{e(FAQ_TITULO[lang])}</h2>\n      </div>\n'
            f'      <div class="casos-list" data-stagger>\n        {cuerpo}\n      </div>\n    </div>\n  </section>')


def a_h1(seccion: str, ident: str) -> str:
    """El título de la primera sección de una página interior pasa de h2 a h1 (una página, un h1)."""
    nuevo, n = re.subn(r'<h2 (class="display h-xl" id="%s") data-split>(.*?)</h2>' % ident, r"<h1 \1 data-reveal>\2</h1>", seccion, flags=re.S)
    if n != 1:
        raise SystemExit(f"[plantilla] no hay un h2 «{ident}» que pasar a h1")
    return nuevo


# ---------------------------------------------------------------- la página
def pagina(lang: str, pg: str) -> str:
    x = textos(lang)
    if pg == "home":   # la portada es una página propia (mapa 3D con capítulos), no sale de la plantilla
        import portada
        return portada.render(lang, dict(x, _fecha=fecha_larga(lang)), head_nuevo(lang, pg, x), ruta,
                              lambda r: r if lang == "en" else r + ("&" if "?" in r else "?") + f"lang={lang}", LAB_URL, EMAIL, FILAS, script_idioma)
    if pg == "research":   # Neuroscience Lab: página propia, como la portada
        import laboratorio
        return laboratorio.render(lang, dict(x, _fecha=fecha_larga(lang)), head_nuevo(lang, pg, x), ruta,
                                  lambda r: r if lang == "en" else r + ("&" if "?" in r else "?") + f"lang={lang}", LAB_URL, EMAIL, FILAS, script_idioma)
    p = Plantilla(PLANTILLA)
    rp, rs = p.rp, p.re_sub
    ll = "" if lang == "en" else f"lang={lang}"   # el inglés es el idioma por omisión: las URL no llevan ?lang=en
    app = lambda r: r if not ll else r + ("&" if "?" in r else "?") + ll  # noqa: E731
    data_precios = ruta(lang, "studies") + "#precios"

    # ---- documento
    rp('<html lang="es">', f'<html lang="{lang}">', 1)
    # El comentario de edición empieza ANTES de <title> y lo nombra en su texto: hay que partir de su apertura.
    rs(r"<!--\s*═+\s*ZONA EDITABLE Nº 1 ·.*?FIN DE LA ZONA EDITABLE Nº 1 ═+ -->", lambda m: head_nuevo(lang, pg, x), 1)
    rs(r"<!-- ═+ IDIOMA \(ES / ID\) ═+.*?</script>", lambda m: script_idioma(lang, x), 1)
    rs(r"<script>\s*/\* ── Idioma: traduce textos y atributos antes de las animaciones ── \*/.*?</script>", "", 1)

    # ---- cabecera y menú: ahora enlazan a páginas
    rp('aria-label="Canales y emisoras que sintonizamos"', f'aria-label="{e(x["aria_logos"])}"', 1)
    # Sin logos de emisoras de un país: la tira muestra los tipos de fuente, en el idioma activo.
    tipos = "".join(f'<span class="mono" style="font-size:13px;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap;opacity:.7">{e(t)}</span>'
                    for t in x["fuentes"].split(" · ")[:6])
    rs(r'(<div class="logos-track" id="logoTrack">).*?(\n    </div>\n  </div>\n  </div>\n  <script defer)', lambda m: m.group(1) + tipos + m.group(2), 1)
    rp('<span>Sintonizando</span><b id="loaderSrc">América TV</b>', f'<span>{e(x["loader_tuning"])}</span><b id="loaderSrc">Radio</b>', 1)
    fu = json.dumps(x["fuentes"].split(" · ")[:6], ensure_ascii=False)
    rs(r"var SOURCES = \[[^\]]*\];", lambda m: "var SOURCES = " + fu + ";", 1)

    def enlaces(menu: bool) -> str:
        items = []
        for destino in ("research", "studies"):
            act = ' class="active" aria-current="page"' if destino == pg else ""
            items.append(f'<a href="{ruta(lang, destino)}"{act}>{e(x["pg_" + destino])}</a>')
        items.append(f'<a href="{app("/platform/")}">{e(x["n_chat"])}</a>')
        return "\n    ".join(items) + "\n"
    rs(r'(<nav class="nav-links" aria-label=")[^"]*(">).*?(</nav>)',
       lambda m: m.group(1) + e(x["aria_nav"]) + m.group(2) + "\n    " + enlaces(False) + "  " + m.group(3), 1)
    rs(r'(<nav class="menu-links" aria-label=")[^"]*(">).*?(</nav>)',
       lambda m: m.group(1) + e(x["aria_menu"]) + m.group(2) + "\n    " + enlaces(True)
       + f'    <a href="{app("/platform/")}" id="menuCuenta" hidden>{e(x["n_login"])}</a>\n  ' + m.group(3), 1)
    switch = "".join(
        f'<a href="{ruta(o, pg)}" hreflang="{o}" lang="{o}" data-lang="{o}" aria-current="{str(o == lang).lower()}">{o.upper()}</a>'
        for o in LANGS)
    rs(r'<span class="lang" role="group" aria-label="[^"]*">.*?</span>',
       f'<span class="lang" role="group" aria-label="{e(x["aria_lang"])}">{switch}</span>', 1)
    rp('id="navPlanes" class="btn btn-lime btn-nav magnetic" href="/datos/planes" data-cursor="Ir">Ver planes</a>',
       f'id="navPlanes" class="btn btn-lime btn-nav magnetic" href="{app("/platform/")}" data-cursor="Ir">{e(x["n_access"])}</a>', 1)
    rp('aria-label="Abrir menú"', f'aria-label="{e(x["menu_open"])}"', 1)
    rp("'Cerrar menú'", "'" + x["menu_close"].replace("'", "\\'") + "'", 1)
    rp("'Abrir menú'", "'" + x["menu_open"].replace("'", "\\'") + "'", 1)
    # El enlace «Entrar al panel» apuntaba a dashboard.zonorah.com, que no existe: se quita.
    rp('<div class="menu-foot"><a href="https://dashboard.zonorah.com" target="_blank" rel="noopener">Entrar al panel</a><span>hola@zonorah.com</span></div>',
       f'<div class="menu-foot"><span>{EMAIL}</span></div>', 1)

    # ---- hero (solo en la portada)
    # Titular de la portada: la frase de marca en dos líneas (como «The cloud is a place.» en la referencia)
    p1, p2 = x["hero_lead"].split(", ", 1)
    rp('<span class="line-inner">Radio, TV<br class="br-m"> e internet.</span>', f'<span class="line-inner">{e(p1)},</span>', 1)
    rp('<span class="line-inner">Sintonizados</span>', f'<span class="line-inner"><em>{e(p2)}</em></span>', 1)
    rp('      <span class="line"><span class="line-inner"><em>las 24 horas.</em></span></span>\n', '', 1)
    rp('<h1 class="display h-xxl hero-title" id="heroTitle">', '<p class="wm-eyebrow" data-reveal>Zonorah</p>\n    <h1 class="display h-xxl hero-title" id="heroTitle">', 1)
    # Capítulos del mapa (el texto lleva marcadores {R}, {T}… que el script rellena con las cifras reales)
    cap = lambda n, eye, h, pr, extra="", cls="": (f'<div class="wm-chap{cls}"><p class="wm-eyebrow">{eye}</p><h2>{h}</h2><p>{pr}</p>{extra}</div>')  # noqa: E731
    cta_fin = f'<a class="btn btn-lime magnetic" href="{app("/platform/")}" data-cursor="Ir">{e(x["hero_cta1"])}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a>'
    capitulos = "".join([
        cap(1, "01 · " + e(x["wm_e1"]), e(x["wm_h1"]), e(x["wm_p1"])),
        cap(2, "02 · " + e(x["wm_e2"]), e(x["wm_h2"]), e(x["wm_p2"])),
        cap(3, "03 · " + e(x["wm_e3"]), e(x["wm_h3"]), e(x["wm_p3"])),
        cap(4, "04 · " + e(x["wm_e4"]), e(x["wm_h4"]), e(x["wm_p4"])),
        cap(5, "Zonorah", "<em>" + e(x["hero_lead"]) + "</em>", e(x["wm_p5"]), cta_fin, " end")])
    rp('<!--WM-CHAPTERS-->', capitulos, 1)
    rp('href="/datos/planes" data-cursor="Ir">Empieza gratis', f'href="{app("/platform/")}" data-cursor="Ir">{e(x["hero_cta1"])}', 1)
    rp('href="#como" data-scroll data-cursor="Bajar">Cómo funciona', f'href="{ruta(lang, "studies")}" data-cursor="Ir">{e(x["hero_cta2"])}', 1)

    # ---- preguntas flotantes
    citas = ["“Me enteré por un cliente, no por mi equipo.”", "“Grabamos la radio a mano cada mañana.”",
             "“La emisora local no sale en ningún informe.”", "“Lo vimos tres días tarde.”",
             "“Nadie escucha los fines de semana.”", "“El clipping llega en PDF y sin audio.”",
             "“Pagamos por menciones que no nos interesan.”"]
    for i, viejo in enumerate(citas, 1):
        rp(f">{viejo}<", f">{e(x[f'q{i}'])}<", 1)
    rp("Enterarte de lo tuyo no debería ser un turno de guardia.", e(x["problema_h"]), 1)

    # ---- método: los cuatro pasos
    rp('data-split>Cómo funciona</h2>', f'data-split>{e(x["como_h"])}</h2>', 1)
    for n, viejo, nuevo in (("1", "24 h · en continuo", "s1r"), ("2", "Whisper · español", "s2r"),
                            ("3", "Análisis · IA", "s3r"), ("4", "07:00 · o en &lt;3 min", "s4r")):
        rp(f"<span>Paso 0{n}</span><span>{viejo}</span>", f'<span>{e(x["step"])} 0{n}</span><span>{e(x[nuevo])}</span>', 1)
    for viejo, k in (("Captura", "s1t"), ("Transcripción", "s2t"), ("Análisis", "s3t"), ("Entrega", "s4t")):
        rp(f"<h3>{viejo}</h3>", f"<h3>{e(x[k])}</h3>", 1)
    for viejo, k in (
            ("Grabamos la emisión completa de cada fuente que elijas. Si una cae, reconectamos.", "s1p"),
            ("Audio a texto con marcas de tiempo. Locución rápida y acentos locales incluidos.", "s2p"),
            ("Por cada mención: quién habla, de qué, en qué tono y si es urgente según tus reglas.", "s3p"),
            ("Informe diario a la hora que elijas. Si algo es crítico, alerta en menos de 3 minutos.", "s4p")):
        rp(f"<p>{viejo}</p>", f"<p>{e(x[k])}</p>", 1)
    tags = [[x["s1g1"], x["s1g2"], x["s1g3"], x["s1g4"]], [x["s2g1"], x["s2g2"], x["s2g3"]],
            [x["s3g1"], x["s3g2"], x["s3g3"], x["s3g4"]], [x["s4g1"], x["s4g2"], x["s4g3"]]]
    it = iter(tags)
    rs(r'<ul class="step-tags">.*?</ul>',
       lambda m: '<ul class="step-tags">' + "".join(f"<li>{e(t)}</li>" for t in next(it)) + "</ul>", 4)
    rs(r'<div class="vis-tags">.*?</div>',
       f'<div class="vis-tags"><span>{e(x["v3a"])}<b>{e(x["v3av"])}</b></span><span>{e(x["v3b"])}<b>{e(x["v3bv"])}</b></span>'
       f'<span>{e(x["v3c"])}<b>{e(x["v3cv"])}</b></span><span class="hot">{e(x["v3d"])}<b>{e(x["v3dv"])}</b></span></div>', 1)
    rs(r'<div class="vis-mail">.*?<div class="row">.*?</div>\s*</div>',
       f'<div class="vis-mail"><div class="mono"><span>{e(x["v4t"])}</span><span>07:00</span></div>'
       f'<strong>{e(x["v4h"])}</strong>{e(x["v4p"])}<div class="row"><span class="neg">{e(x["v4r1"])}</span>'
       f'<span>{e(x["v4r2"])}</span><span>{e(x["v4r3"])}</span></div></div>', 1)

    # ---- estudios de muestra
    rp('data-split>Informes</h2>', f'data-split>{e(x["inf_h"])}</h2>', 1)
    rs(r'(<p class="mono inf-meta" data-reveal>).*?(</p>)', lambda m: m.group(1) + e(x["inf_meta"]) + m.group(2), 1)
    rp('src="informes/', 'src="/informes/' + ("id/" if lang == "id" else ""), None)
    for slug, en, es, idn in SECTORES:
        nombre = {"en": en, "es": es, "id": idn}[lang]

        def tarjeta(m, nombre=nombre, nombre_es=es):
            b = m.group(0)
            n, pg_ = re.search(r"(\d+) menciones · (\d+) págs · PDF", b).groups()
            b = b.replace(f"Portada del informe {nombre_es}", x["inf_alt"].format(name=nombre))
            b = b.replace(f'<span class="inf-cover-t">{nombre_es}</span>', f'<span class="inf-cover-t">{e(nombre)}</span>')
            b = b.replace(f"<h3>{nombre_es}</h3>", f"<h3>{e(nombre)}</h3>")
            b = re.sub(r"\d+ menciones · \d+ págs · PDF", x["inf_data"].format(n=n, p=pg_), b)
            return b.replace("Descargar PDF</span>", e(x["inf_dl"]) + "</span>")
        rs(r'<a class="inf" href="/datos/informes/' + re.escape(slug) + r'".*?</a>', tarjeta, 1)

    # ---- acceso y precios
    # Precios en dólares estadounidenses (mismas cifras que los antiguos precios en soles (1 S/ = 1 US$)).
    for viejo, nuevo in (("S/ 89", "US$ 89"), ("S/ 229", "US$ 229"), ("S/ 429", "US$ 429"), ("S/ 0", "US$ 0")):
        p.s = p.s.replace(viejo, nuevo)
    if COBRO_ACTIVO:
        # Con el cobro conectado no hay promoción: el precio no va tachado ni «a 0».
        p.s = re.sub(r"<s>(US\$ \d+)</s> US\$ 0", r"\1", p.s)
    rp('data-split>Precios</h2>', f'data-split>{e(x["precios_h"])}</h2>', 1)
    rp("Todos los planes, gratis hasta el 31 de diciembre de 2026. Sin datos de pago.", e(x["precios_lead"]), 1)
    for viejo, k in (("Profesional", "p1n"), ("Intensivo", "p2n"), ("Redacción", "p3n")):
        rp(f"<div class=\"mono\"><span>{viejo}</span>", f'<div class="mono"><span>{e(x[k])}</span>', 1)
    rp('<span class="tag">Más elegido</span>', f'<span class="tag">{e(x["p_pop"])}</span>', 1)
    for viejo, k in (("Para periodistas, docentes e investigadores.", "p1b"), ("Para quien trabaja con los datos a diario.", "p2b"),
                     ("Para redacciones, equipos de investigación y agencias.", "p3b")):
        rp(f'<p class="body">{viejo}</p>', f'<p class="body">{e(x[k])}</p>', 1)
    for viejo, k in (("100 preguntas a la IA al día", "p1l1"), ("Comparador y gráficos para insertar", "p1l2"),
                     ("Descargas CSV sin límite", "p1l3"), ("Laboratorio de estadística", "p1l4"),
                     ("500 preguntas a la IA al día", "p2l1"), ("Todo lo de Profesional", "p2l2"),
                     ("5 veces más consultas", "p2l3"), ("2.000 preguntas a la IA al día", "p3l1"),
                     ("Todo lo de Intensivo", "p3l2"), ("20 veces más consultas", "p3l3")):
        rp(f"</svg>{viejo}</li>", f"</svg>{e(x[k])}</li>", 1)
    rp("</svg>Gratis hasta el 31/12</li>", f'</svg>{e(x["p2l4"])}</li>', 2)
    # todos los planes de pago incluyen un informe a medida con sesiones de trabajo
    li = '<li><svg aria-hidden="true"><use href="#i-check"/></svg>' + e(x["pl_inf"]) + '</li>\n        '
    rs(r'(</ul>\s*<a class="btn btn-(?:ghost|lime)" href="/datos/planes\?plan=)', lambda m: li + m.group(1), 3)
    rp("Activar gratis", e(x["p_cta"]), 3)
    # ---- el plan gratis, a la vista: en los precios y bajo los botones de la portada
    flecha = '<svg aria-hidden="true"><use href="#i-arrow"/></svg>'
    gratis = (f'<div class="free-plan" data-reveal><div><h3>{e(x["free_h"])}</h3><p>{e(x["free_p"])}</p></div>'
              f'<a class="btn btn-lime magnetic" href="{app("/platform/planes")}" data-cursor="Ir">{e(x["free_cta"])}{flecha}</a></div>')
    rs(r'(<p class="lead" style="margin-top:48px" data-reveal>)', lambda m: gratis + m.group(1), 1)
    rs(r'(<div class="hero-ctas" data-reveal>.*?</div>)', lambda m: m.group(1) +
       f'\n      <p class="mono hero-free" data-reveal>{e(x["free_hero"])}</p>', 1)
    rs(r'(<p class="lead" style="margin-top:48px" data-reveal>).*?(</p>)',
       lambda m: m.group(1) + e(x["p_foot"]) + f'<a href="mailto:{EMAIL}?subject={e(x["mail_subject"]).replace(" ", "%20")}" style="text-decoration:underline">'
       + e(x["p_foot_a"]) + "</a>." + m.group(2), 1)

    # ---- preguntas frecuentes: se borra la sección
    rs(r"<!-- ═+ FAQ ═+ -->\s*<section class=\"faq.*?</section>", "", 1)

    # ---- contacto (cierra todas las páginas)
    rp("Deja de enterarte tarde.", e(x["demo_h"]), 1)
    rp("Te enseñamos el panel con tus propias fuentes en 15 minutos. Si encaja, tu primer informe llega mañana.", e(x["demo_lead"]), 1)
    rp('href="/datos/planes" data-cursor="Ir">Ver planes<svg', f'href="{app("/platform/")}" data-cursor="Ir">{e(x["hero_cta1"])}<svg', 1)
    rp('href="#precios" data-scroll>Ver precios', f'href="{app("/platform/")}">{e(x["demo_prices"])}', 1)
    rp('for="demoEmail">Tu correo</label>', f'for="demoEmail">{e(x["demo_label"])}</label>', 1)
    rp('placeholder="tu@organizacion.es"', f'placeholder="{e(x["demo_ph"])}"', 1)
    rp(">Enviar</button>", f'>{e(x["demo_send"])}</button>', 1)
    rp("O escríbenos y te llamamos hoy mismo", e(x["demo_note"]), 1)
    rp('action="mailto:hola@zonorah.com"', f'action="mailto:{EMAIL}"', 1)

    # ---- pie
    rp("<p>Radio, televisión y streaming escuchados con IA, las 24 horas.</p>", f'<p>{e(x["f_tag"])}</p>', 1)
    cols = iter([
        f'<div class="foot-col"><h4>{e(x["f_lab"])}</h4>'
        + "".join(f'<a href="{ruta(lang, d)}">{e(x["pg_" + d])}</a>' for d in ("research", "studies")) + "</div>",
        f'<div class="foot-col"><h4>{e(x["f_contact"])}</h4><a href="mailto:{EMAIL}">{EMAIL}</a></div>',
        f'<div class="foot-col"><h4>{e(x["f_legal"])}</h4><a href="{ruta(lang, "privacy")}">{e(x["pg_privacy"])}</a>'
        f'<a href="{ruta(lang, "terms")}">{e(x["pg_terms"])}</a></div>'])
    rs(r'<div class="foot-col">.*?</div>', lambda m: next(cols), 3)
    rp("Volver arriba ↑", e(x["f_up"]), 1)
    rp("<span>© 2026 Zonorah</span>", f'<span>© 2026 Zonorah · <time datetime="{UPDATED}">{e(x["updated"])} {fecha_larga(lang)}</time></span>', 1)

    # ---- armar la página con las secciones de la plantilla
    def sec(nombre: str) -> str:
        m = re.search(r'<section class="%s\b.*?</section>' % nombre, p.s, re.S)
        if not m:
            raise SystemExit(f"[plantilla] no encuentro la sección «{nombre}»")
        return m.group(0)
    demo = sec("demo")
    if pg == "home":
        cuerpo = [sec("hero"),
                  seccion_filas(x["home_h"], x["home_lead"], filas(lang, x, "home"), h1=False), demo]
    elif pg == "research":
        cuerpo = [seccion_laboratorio(lang, x, app), demo]
    elif pg == "studies":
        cuerpo = [a_h1(sec("informes"), "infTitle"),
                  seccion_filas(x["pg_data"], x["data_lead"], filas(lang, x, "data"), h1=False), sec("precios"), demo]
    elif pg == "privacy":
        cuerpo = [seccion_filas(x["pg_privacy"], x["privacy_lead"], filas(lang, x, "privacy"), h1=True), demo]
    elif pg == "terms":
        cuerpo = [seccion_filas(x["pg_terms"], x["terms_lead"], filas(lang, x, "terms"), h1=True), demo]
    else:
        raise SystemExit(f"página desconocida: {pg}")
    if pg in FAQ_PAGINAS:
        cuerpo.insert(len(cuerpo) - 1, seccion_faq(lang))        # antes de la demo, al final del contenido
    main = '<main id="top">\n' + "\n".join(cuerpo) + "\n</main>"
    rs(r'<main id="top">.*?</main>', lambda m: main, 1)

    # Scroll nativo: el scroll virtual de ScrollSmoother falla con rueda, trackpad y anclas.
    # El resto de la animación (pines, revelados) no depende de él.
    rp("if (window.ScrollSmoother && !reduce) {", "if (false) {", 1)
    # El logo lleva a la portada (antes «#top»: en las páginas interiores no salía de ahí).
    home = ruta(lang, "home")
    p.s = p.s.replace('<a class="nav-brand magnetic" href="#top" data-scroll>', f'<a class="nav-brand magnetic" href="{home}">')
    p.s = p.s.replace('<a class="foot-brand" href="#top" data-scroll>', f'<a class="foot-brand" href="{home}">')
    # Scroll y revelados a prueba de fallos: sin pines ni recorrido horizontal, y cada bloque aparece
    # al entrar en pantalla (o a los 3,5 s, pase lo que pase). Antes, si un disparador fallaba, la
    # página quedaba en blanco.
    p.s = p.s.replace("desktop: '(min-width: 901px)', mobile: '(max-width: 900px)'", "desktop: '(min-width: 100000px)', mobile: '(min-width: 0px)'")
    rs(r"gsap\.from\(qs, \{[^\n]*\n", "", 1)
    rs(r"gsap\.from\(head, \{[^\n]*\n", "", 1)
    rs(r"gsap\.from\(\$\$\('\.step'\), \{[^\n]*\n", "", 1)
    nuevo_reveal = """    (function () {
      var els = $$('[data-split],[data-reveal],[data-stagger]').filter(function (e) { return !e.closest('.hero'); });
      if (!('IntersectionObserver' in window)) return;
      els.forEach(function (e) { e.classList.add('zv'); });
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -6% 0px' });
      els.forEach(function (e) { io.observe(e); });
      setTimeout(function () { els.forEach(function (e) { e.classList.add('in'); }); }, 3500);
    })();
"""
    rs(r"    \$\$\('\[data-split\]'\)\.forEach.*?(?=    \$\$\('\[data-count\]'\))", lambda m: nuevo_reveal, 1)
    css_extra = """
.free-plan{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;margin:44px 0 0;padding:26px 30px;border:1px dashed rgba(22,51,0,.4);border-radius:22px}
.free-plan h3{font:600 22px/1.2 var(--fd);margin:0 0 6px}
.free-plan p{margin:0;max-width:44em;opacity:.8}
.hero-bottom{flex-wrap:wrap;align-items:center}
.hero-free{flex:0 0 100%;margin:22px 0 0;font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;opacity:.7}
.zv{opacity:0;transform:translateY(22px);transition:opacity .8s ease,transform .8s ease}
.zv.in{opacity:1;transform:none}
.problema-pin{min-height:0;display:block;padding:clamp(96px,14vh,150px) var(--gx)}
.quotes{position:relative;inset:auto;display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:44px}
.q{position:static}
.como-pin{min-height:0;display:block;padding:20px 0 90px}
.signal{display:none}
.como-track{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:16px;transform:none!important}
.step{width:auto;min-height:0;gap:28px;padding:26px 22px}
"""
    i = p.s.rindex("</style>")
    p.s = p.s[:i] + css_extra + p.s[i:]
    # ---- cursor y enlaces a la app
    cur = {"Ir": x["cur_go"], "Ver": x["cur_view"], "Bajar": x["cur_down"], "Abrir PDF": x["cur_pdf"]}
    rs(r'data-cursor="([^"]*)"', lambda m: f'data-cursor="{e(cur[m.group(1)])}"')
    # toda ruta de la app lleva el idioma, para que se abra en el mismo que se está leyendo
    p.s = p.s.replace('href="/datos/planes?plan=', 'href="/platform/?plan=').replace('href="/datos/planes"', 'href="/platform/"').replace('href="/datos/', 'href="/platform/')
    p.s = p.s.replace('"/datos/', '"/platform/').replace('/datos/api/sesion', '/platform/api/sesion')
    rs(r'href="(/platform[^"#?]*)(\?[^"#]*)?"',
       lambda m: m.group(0) if (not ll or "lang=" in (m.group(2) or "")) else f'href="{m.group(1)}{(m.group(2) + "&amp;") if m.group(2) else "?"}{ll}"')
    # Los comentarios de edición de la plantilla (en español) no tienen sentido en la página servida.
    rs(r"<!--.*?-->", "")
    # Red de seguridad: un reemplazo que se coma media página debe fallar, no publicarse.
    for etiqueta in ("<style", "</style>", "<body", "</body>", "<main", "</main>", "<header", "<footer", "</html>"):
        if etiqueta not in p.s:
            raise SystemExit(f"[{lang}/{pg}] la página generada perdió «{etiqueta}»")
    if p.s.count("<style") != PLANTILLA.count("<style"):
        raise SystemExit(f"[{lang}/{pg}] cambió el número de bloques <style>")
    if p.s.count("<h1") != 1:
        raise SystemExit(f"[{lang}/{pg}] debe tener exactamente un h1 y tiene {p.s.count('<h1')}")
    if pg == "studies":   # Reports: mismos textos, con el marco oscuro de la portada y del Lab
        import reportes
        return reportes.nuevo(lang, p.s, dict(x, _fecha=fecha_larga(lang)), head_nuevo(lang, pg, x), ruta, app, LAB_URL, EMAIL, FILAS, script_idioma)
    return p.s


PALABRAS_ES = re.compile(r"[áéíóúñ¿¡]|\b(el|la|los|las|de|del|para|con|por|una|que|es|se|su|tu|sus|y|o|en|al|más|sin|cada|todo|gratis|planes|precios|empieza|cómo)\b", re.I)
REF_PAIS = re.compile(r"per[uú]|peruan|senamhi", re.I)


def texto_visible(s: str) -> str:
    t = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", s, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "\n", t))


def revisar(s: str, lang: str) -> list:
    t = texto_visible(s)
    avisos = [f"país: «{l.strip()[:70]}»" for l in t.split("\n") if REF_PAIS.search(l)]
    if lang != "es":
        avisos += [f"español: «{l.strip()[:70]}»" for l in t.split("\n") if len(l.strip()) > 2 and PALABRAS_ES.search(l)]
    return avisos


NO_ENCONTRADA = {
    "en": ("Page not found", "The page you are looking for does not exist or has moved.", "Go to the home page"),
    "es": ("Página no encontrada", "La página que buscas no existe o ha cambiado de sitio.", "Ir a la portada"),
    "id": ("Halaman tidak ditemukan", "Halaman yang Anda cari tidak ada atau telah dipindahkan.", "Ke beranda"),
}


def pagina_404() -> str:
    """Una URL que no existe debe responder 404, no la portada con un 200 (Cloudflare Pages
    trata un sitio sin `404.html` como una app de una sola página y devuelve `index.html`)."""
    bloques = "".join(
        f'<section lang="{l}"><h2>{e(t)}</h2><p>{e(d)}</p><p><a href="{ruta(l, "home")}">{e(a)} →</a></p></section>'
        for l, (t, d, a) in NO_ENCONTRADA.items())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>404 · Zonorah</title>
<meta name="robots" content="noindex,follow">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap" rel="stylesheet">
<style>body{{margin:0;background:#0b1f00;color:#eaf7dc;font:400 18px/1.6 'Archivo',system-ui,sans-serif;padding:clamp(32px,8vw,96px) clamp(20px,6vw,80px)}}
p.k{{font:500 13px ui-monospace,Menlo,monospace;letter-spacing:.16em;text-transform:uppercase;color:#9fe870;margin:0 0 28px}}
section{{margin:0 0 40px}}h2{{font-size:clamp(28px,5vw,48px);line-height:1.1;margin:0 0 8px;font-stretch:90%}}
p{{margin:0 0 12px;color:#cfe3bd}}a{{color:#9fe870;font-weight:700}}</style>
</head>
<body><p class="k">404 · Zonorah</p>{bloques}</body>
</html>
"""


def escribir(r: Path, texto: str):
    r.parent.mkdir(parents=True, exist_ok=True)
    r.write_text(texto, encoding="utf-8")


def destino(lang: str, pg: str) -> Path:
    return PUBLIC / ruta(lang, pg).strip("/") / "index.html" if ruta(lang, pg) != "/" else PUBLIC / "index.html"


PLATAFORMA_PUBLICA = ["", "planes", "metodologia", "comparar", "privacidad"]


def llms_full() -> str:
    x = textos("en")
    pl = ("- Free: one source and 1 hour of listening a week, no card. When it runs out, wait 7 days or subscribe.\n"
          "- Professional: US$ 89 per month at list price, 100 AI questions a day.\n"
          "- Intensive: US$ 229 per month at list price, 500 AI questions a day.\n"
          "- Newsroom: US$ 429 per month at list price, 2,000 AI questions a day.\n")

    def bloque(pg):
        out = f"## {x['pg_' + pg]}\n\n{url('en', pg)}\n\n"
        lead = {"home": x["home_lead"], "research": x["research_lead"],
                "studies": x["studies_lead"], "privacy": x["privacy_lead"],
                "terms": x["terms_lead"]}[pg]
        out += lead + "\n\n"
        for pre in FILAS.get(pg, ()):
            out += f"### {x[pre + 'm']}: {x[pre + 'h']}\n\n{x[pre + 'p']}\n\n"
            if x.get(pre + "x"):
                out += f"{x[pre + 'x']}\n\n"
        return out
    pasos = "".join(f"{i}. {x[f's{i}t']}. {x[f's{i}p']}\n" for i in range(1, 5))
    return (f"# Zonorah, Media Neuroscience Lab\n\n> {x['d_home']}\n\nLast updated: {UPDATED}\n\n{x['hero_lead']}\n\n"
            + bloque("home") + f"## How the numbers are made\n\n{pasos}\n"
            + "".join(bloque(p) for p in ("research",)) + f"### Access\n\n{x['precios_lead']}\n\n{pl}\n"
            + bloque("studies") + bloque("privacy") + bloque("terms") + f"Contact: {EMAIL}\n\n## Other languages\n\n"
            + "".join(f"- {NOMBRES[l]}: {url(l, 'home')}\n" for l in ("es", "id")))


def main():
    comprobar()
    total = 0
    for lang in LANGS:
        for pg in PAGINAS:
            s = pagina(lang, pg)
            escribir(destino(lang, pg), s)
            total += 1
            avisos = revisar(s, lang)
            # Residuos legítimos: nombres de emisoras, la cita literal en español de la muestra y «El Niño».
            if avisos:
                print(f"  [{lang}/{pg}] {len(avisos)} aviso(s): " + " | ".join(avisos[:8]))
    print(f"  {total} páginas")
    escribir(PUBLIC / "404.html", pagina_404())
    urls = "".join(
        f"<url><loc>{url(l, pg)}</loc><lastmod>{UPDATED}</lastmod>"
        + "".join(f'<xhtml:link rel="alternate" hreflang="{m}" href="{url(m, pg)}"/>' for m in LANGS)
        + f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("en", pg)}"/></url>\n'
        for pg in PAGINAS for l in LANGS)
    urls += "".join(f"<url><loc>{SITE}/platform/{p}</loc><lastmod>{UPDATED}</lastmod></url>\n" for p in PLATAFORMA_PUBLICA)
    escribir(PUBLIC / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
             'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot"]
    grupo = lambda ua: f"User-agent: {ua}\nAllow: /\nDisallow: /platform/api/\nDisallow: /datos/api/\n\n"  # noqa: E731
    escribir(PUBLIC / "robots.txt",
             "# Zonorah publica su metodología y sus cifras para que se citen: se permite a todos los rastreadores,\n"
             "# incluidos los de buscadores con IA. En /platform se indexan sus páginas públicas; su API y los informes de clientes no.\n"
             + grupo("*") + "".join(grupo(b) for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n")
    x = textos("en")
    escribir(PUBLIC / "llms.txt",
             f"# Zonorah, Media Neuroscience Lab\n\n> {x['d_home']}\n\n{x['home_lead']}\n\n## Pages\n\n"
             + "".join(f"- [{x['pg_' + pg]}]({url('en', pg)}): {x['d_' + pg]}\n" for pg in PAGINAS)
             + "\n## Other languages\n\n" + "".join(f"- [{NOMBRES[l]}]({url(l, 'home')})\n" for l in ("es", "id"))
             + f"\n## More\n\n- [Full content as plain text]({SITE}/llms-full.txt)\n"
             + f"- [Zonorah Platform]({SITE}/platform/): the application (comparator, charts, CSV downloads, AI assistant)\n"
             + f"- [Plans and pricing]({SITE}/platform/planes): free plan and paid subscriptions\n"
             + f"- [Platform methodology]({SITE}/platform/metodologia): how the platform counts and what the numbers mean\n"
             + f"- [Comparator]({SITE}/platform/comparar): compare the airtime that media give to a word\n"
             + f"- [Platform privacy]({SITE}/platform/privacidad): what the platform stores and how to delete an account\n"
             + f"\n## Cite\n\n{CITA}\n\n## Contact\n\n{EMAIL}\n")
    escribir(PUBLIC / "llms-full.txt", llms_full())
    print("  404.html  sitemap.xml  robots.txt  llms.txt  llms-full.txt")


if __name__ == "__main__":
    main()
