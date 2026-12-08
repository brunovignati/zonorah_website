"""Portada de zonorah.com: un mapa mundial de puntos en 3D que se recorre con el scroll (radios, TV y streaming por país),
y debajo las secciones del sitio. Todo el texto nuevo está aquí en los tres idiomas; el resto sale de content.py."""
import json
from pathlib import Path
from html import escape as e

TOT = json.loads((Path(__file__).parent / "totales.json").read_text())

# clave: (en, es, id)
P = {
    "eyebrow": ("Open data · every country · every dial", "Datos abiertos · cada país · cada dial", "Data terbuka · setiap negara · setiap dial"),
    "h1a": ("What world think,", "Lo que piensa el mundo,", "Apa yang dipikirkan dunia,"),
    "h1b": ("turned into data.", "convertido en datos.", "menjadi data."),
    "cta_map": ("Explore the map", "Explorar el mapa", "Jelajahi peta"),
    "cta_how": ("How it works", "Cómo funciona", "Cara kerja"),
    "hero_note": ("From open directories: Radio Browser and iptv-org. Free plan, no card.", "De directorios abiertos: Radio Browser e iptv-org. Plan gratis, sin tarjeta.", "Dari direktori terbuka: Radio Browser dan iptv-org. Paket gratis, tanpa kartu."),
    "c1e": ("01 · Radio", "01 · Radio", "01 · Radio"),
    "c1h": ("{R} radio stations. <em>Each one a voice.</em>", "{R} emisoras de radio. <em>Cada una, una voz.</em>", "{R} stasiun radio. <em>Masing-masing satu suara.</em>"),
    "c1p": ("From neighbourhood FM to national networks, in every country with an open directory.", "Del FM de barrio a las redes nacionales, en cada país con un directorio abierto.", "Dari FM lingkungan hingga jaringan nasional, di setiap negara dengan direktori terbuka."),
    "c2e": ("02 · Television", "02 · Televisión", "02 · Televisi"),
    "c2h": ("{T} TV channels. <em>The picture beside the voice.</em>", "{T} canales de TV. <em>La imagen junto a la voz.</em>", "{T} kanal TV. <em>Gambar di samping suara.</em>"),
    "c2p": ("Public broadcasters, news, sports, music and children's TV, country by country.", "Televisión pública, noticias, deportes, música e infantiles, país por país.", "Penyiar publik, berita, olahraga, musik dan TV anak, negara demi negara."),
    "c3e": ("03 · Streaming", "03 · Streaming", "03 · Streaming"),
    "c3h": ("{S} streaming channels. <em>The newest dial.</em>", "{S} canales de streaming. <em>El dial más nuevo.</em>", "{S} kanal streaming. <em>Dial terbaru.</em>"),
    "c3p": ("Live channels from Pluto TV, XITE and Rakuten TV: the part of the dial that has no transmitter.", "Canales en vivo de Pluto TV, XITE y Rakuten TV: la parte del dial que no tiene transmisor.", "Kanal langsung dari Pluto TV, XITE dan Rakuten TV: bagian dial yang tak punya pemancar."),
    "c4e": ("04 · Signal", "04 · Señal", "04 · Sinyal"),
    "c4h": ("Every signal can become <em>a measurement.</em>", "Cada señal puede volverse <em>una medición.</em>", "Setiap sinyal bisa menjadi <em>sebuah pengukuran.</em>"),
    "c4p": ("Zonorah records radio, TV and YouTube and counts how much airtime a word gets.", "Zonorah graba radio, TV y YouTube y cuenta cuánto tiempo en el aire recibe una palabra.", "Zonorah merekam radio, TV dan YouTube dan menghitung berapa lama sebuah kata mengudara."),
    "c4n": ("Illustrative: the lines show the idea, not real traffic.", "Ilustrativo: las líneas muestran la idea, no tráfico real.", "Ilustrasi: garis menunjukkan ide, bukan lalu lintas nyata."),
    "c5e": ("05 · The platform", "05 · La plataforma", "05 · Platform"),
    "c5h": ("One word. <em>Every dial.</em>", "Una palabra. <em>Todos los diales.</em>", "Satu kata. <em>Semua dial.</em>"),
    "c5p": ("Pick a word and the platform counts its airtime across stations, compares it and answers from real transcripts.", "Elige una palabra y la plataforma cuenta su tiempo en el aire entre emisoras, la compara y responde desde transcripciones reales.", "Pilih sebuah kata dan platform menghitung durasinya di berbagai stasiun, membandingkannya dan menjawab dari transkrip nyata."),
    "c5l": ("See the platform →", "Ver la plataforma →", "Lihat platform →"),
    "pn_t": ("Airtime for a word", "Tiempo en el aire de una palabra", "Durasi tayang sebuah kata"),
    "pn_w": ("your word", "tu palabra", "kata Anda"),
    "pn_s": ("Station A", "Emisora A", "Stasiun A"), "pn_s2": ("Station B", "Emisora B", "Stasiun B"), "pn_s3": ("Station C", "Emisora C", "Stasiun C"), "pn_s4": ("Channel D", "Canal D", "Kanal D"),
    "pn_i": ("Illustrative", "Ilustrativo", "Ilustrasi"),
    "fin_t": ("What world think, turned into data.", "Lo que piensa el mundo, convertido en datos.", "Apa yang dipikirkan dunia, menjadi data."),
    "fin_s": ("Open data: Radio Browser, iptv-org, Natural Earth. Flows are illustrative.", "Datos abiertos: Radio Browser, iptv-org, Natural Earth. Los flujos son ilustrativos.", "Data terbuka: Radio Browser, iptv-org, Natural Earth. Aliran bersifat ilustrasi."),
    # ---- secciones de abajo
    "d_e": ("The data", "Los datos", "Data"),
    "d_h": ("What is on the air, <em>counted.</em>", "Lo que está en el aire, <em>contado.</em>", "Yang mengudara, <em>dihitung.</em>"),
    "d1": ("countries", "países", "negara"), "d1p": ("with at least one radio station in the open directories.", "con al menos una emisora de radio en los directorios abiertos.", "dengan minimal satu stasiun radio di direktori terbuka."),
    "d2": ("radio stations", "emisoras de radio", "stasiun radio"), "d2p": ("listed by Radio Browser, a community directory of internet radio.", "listadas por Radio Browser, un directorio comunitario de radio por internet.", "tercatat di Radio Browser, direktori komunitas radio internet."),
    "d3": ("TV channels", "canales de TV", "kanal TV"), "d3p": ("from the iptv-org database, open and checked by volunteers.", "de la base de datos de iptv-org, abierta y revisada por voluntarios.", "dari basis data iptv-org, terbuka dan diperiksa relawan."),
    "d4": ("streaming channels", "canales de streaming", "kanal streaming"), "d4p": ("from Pluto TV, XITE and Rakuten TV, the streaming services in that database.", "de Pluto TV, XITE y Rakuten TV, los servicios de streaming de esa base.", "dari Pluto TV, XITE dan Rakuten TV, layanan streaming di basis data itu."),
    "d_src": ("A snapshot: the directories change every day. Sources: Radio Browser · iptv-org · Natural Earth.", "Una instantánea: los directorios cambian cada día. Fuentes: Radio Browser · iptv-org · Natural Earth.", "Sebuah cuplikan: direktori berubah setiap hari. Sumber: Radio Browser · iptv-org · Natural Earth."),
    "mq1": ("Built on open data", "Construido sobre datos abiertos", "Dibangun di atas data terbuka"),
    "p_e": ("The platform", "La plataforma", "Platform"),
    "p_h": ("From the broadcast <em>to the number.</em>", "De la emisión <em>al número.</em>", "Dari siaran <em>menjadi angka.</em>"),
    "p_i": ("Four steps, the same for every station: this is how a signal becomes a figure you can check.", "Cuatro pasos, iguales para cada emisora: así se convierte una señal en una cifra que se puede comprobar.", "Empat langkah, sama untuk setiap stasiun: begini sinyal menjadi angka yang bisa diperiksa."),
    "l_e": ("Neuroscience Lab", "Neuroscience Lab", "Neuroscience Lab"),
    "l_h": ("We lead research on broadcast media <em>to open it up.</em>", "Lideramos investigación sobre medios de difusión <em>para abrirla.</em>", "Kami memimpin riset media siaran <em>untuk membukanya.</em>"),
    "l_more": ("The laboratory →", "El laboratorio →", "Laboratorium →"),
    "mq2": ("Where the instrument is used", "Dónde se usa el instrumento", "Di mana instrumen ini dipakai"),
    "s_e": ("Start", "Empieza", "Mulai"),
    "s_h": ("Listen to the world. <em>Start free.</em>", "Escucha al mundo. <em>Empieza gratis.</em>", "Dengarkan dunia. <em>Mulai gratis.</em>"),
    "s_mail": ("Write to us", "Escríbenos", "Hubungi kami"),
    "nav_story": ("The map", "El mapa", "Peta"), "nav_data": ("The data", "Los datos", "Data"), "nav_plat": ("The platform", "La plataforma", "Platform"),
    "nav_lab": ("Neuroscience Lab", "Neuroscience Lab", "Neuroscience Lab"), "nav_method": ("Method", "Método", "Metode"),
    "nav_cta": ("Get access", "Obtener acceso", "Dapatkan akses"), "skip": ("Skip to the data", "Saltar a los datos", "Lewati ke data"),
}
FIELDS = ("Computational social science", "Media psychology", "Computational cognitive neuroscience")


def render(lang: str, x: dict, head: str, ruta, app, LAB_URL: str, EMAIL: str, FILAS: dict, script_idioma) -> str:
    i = {"en": 0, "es": 1, "id": 2}[lang]
    fmt = lambda n: f"{n:,}".replace(",", "," if lang == "en" else ".")  # noqa: E731
    t = lambda k: P[k][i].replace("{R}", fmt(TOT["r"])).replace("{T}", fmt(TOT["t"])).replace("{S}", fmt(TOT["s"]))  # noqa: E731
    nav = [(ruta(lang, d), x["pg_" + d]) for d in ("method", "research", "data", "studies")] + [(app("/platform/"), x["n_chat"])]
    navh = "".join(f'<a href="{h}">{e(n)}</a>' for h, n in nav)
    langs = "".join(f'<a href="{ruta(l, "home")}"{" aria-current=true" if l == lang else ""} hreflang="{l}">{l.upper()}</a>' for l in ("en", "es", "id"))
    flecha = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
    plat = app("/platform/")
    steps = "".join(
        f'<article class="pn pn{n}"><span class="pn-n">0{n}</span><h3>{e(x[f"s{n}t"])}</h3><p>{e(x[f"s{n}p"])}</p></article>' for n in (1, 2, 3, 4))
    rr = FILAS["research"]
    cards = f'<article class="hc hc-intro"><p class="eb">{e(t("l_e"))}</p><h2>{t("l_h")}</h2><p>{e(x["research_lead"])}</p><a class="lnk" href="{ruta(lang, "research")}">{e(t("l_more"))}</a></article>'
    for pre in ("rr4", "rr5", "rr6", "rr3"):
        ex = x.get(pre + "x", "")
        link = f'<a class="lnk" href="{LAB_URL}" target="_blank" rel="noopener noreferrer">{e(ex)}</a>' if pre == "rr3" and ex else ""
        cards += (f'<article class="hc"><p class="eb">{e(x[pre + "m"])}</p><h3>{e(x[pre + "h"])}</h3><p>{e(x[pre + "p"])}</p>{link}</article>')
    stats = [(TOT["c"], "d1", "d1p"), (TOT["r"], "d2", "d2p"), (TOT["t"], "d3", "d3p"), (TOT["s"], "d4", "d4p")]
    sl = "".join(f'<div class="st st{n}"><b data-n="{v}">{fmt(v)}</b><h3>{e(t(a))}</h3><p>{e(t(b))}</p></div>' for n, (v, a, b) in enumerate(stats, 1))
    fuentes = "".join(f'<span>{e(s)}</span><i></i>' for s in ("Radio Browser", "iptv-org", "Natural Earth", "Pluto TV", "XITE", "Rakuten TV")) * 3
    campos = "".join(f'<span>{e(s)}</span><i></i>' for s in FIELDS) * 4
    foot = "".join(f'<a href="{ruta(lang, d)}">{e(x["pg_" + d])}</a>' for d in ("method", "research", "data", "studies", "privacy", "terms"))
    strs = {k: P[k][i] for k in P if k.startswith(("pn_",))}
    cfg = json.dumps({"lang": lang, "t": strs, "lima": [-77.04, -12.05]}, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="{lang}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{head}
{script_idioma(lang, x)}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..800&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/map/portada.css?v=4">
<noscript><style>.intro{{display:none}}.stage{{position:relative!important;height:auto!important}}</style></noscript>
</head>
<body>
<a class="skip" href="#data">{e(t("skip"))}</a>
<div class="intro" id="intro" aria-hidden="true"><i class="idot"></i><span class="count" id="count">0</span></div>
<header id="hdr"><a class="brand" href="{ruta(lang, "home")}" aria-label="Zonorah">Zonorah<i></i></a>
<nav id="nav" aria-label="Main">{navh}</nav>
<div class="hdr-r"><span class="lang">{langs}</span><a class="pill" href="{plat}">{e(t("nav_cta"))}</a><button id="bur" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i><i></i></button></div></header>

<main>
<section id="story" class="story" aria-label="{e(t("nav_story"))}">
 <div class="stage" id="stage">
  <canvas id="gl" role="img" aria-label="3D dot map of the world: radio stations, TV channels and streaming channels by country"></canvas>
  <div class="vig"></div>
  <div class="ch hero" data-a="-1" data-b=".1">
    <p class="eb rv">{e(t("eyebrow"))}</p>
    <h1><span class="ln"><span>{e(t("h1a"))}</span></span><span class="ln"><span><em>{e(t("h1b"))}</em></span></span></h1>
    <div class="ctas rv"><a class="btn pri" href="{plat}">{e(x["hero_cta1"])}{flecha}</a><a class="btn" href="#story" data-go=".16">{e(t("cta_map"))}</a><a class="btn" href="{ruta(lang, "method")}">{e(t("cta_how"))}</a></div>
    <p class="note rv">{e(t("hero_note"))}</p>
  </div>
  <div class="ch" data-a=".105" data-b=".255"><p class="eb">{e(t("c1e"))}</p><h2>{t("c1h")}</h2><p class="lead">{e(t("c1p"))}</p></div>
  <div class="ch" data-a=".275" data-b=".415"><p class="eb">{e(t("c2e"))}</p><h2>{t("c2h")}</h2><p class="lead">{e(t("c2p"))}</p></div>
  <div class="ch" data-a=".435" data-b=".575"><p class="eb">{e(t("c3e"))}</p><h2>{t("c3h")}</h2><p class="lead">{e(t("c3p"))}</p></div>
  <div class="ch" data-a=".595" data-b=".735"><p class="eb">{e(t("c4e"))}</p><h2>{t("c4h")}</h2><p class="lead">{e(t("c4p"))}</p><p class="side">{e(t("c4n"))}</p></div>
  <div class="ch" data-a=".755" data-b=".905"><p class="eb">{e(t("c5e"))}</p><h2>{t("c5h")}</h2><p class="lead">{e(t("c5p"))}</p><a class="lnk" href="{plat}">{e(t("c5l"))}</a></div>
  <svg class="wire" id="wire" aria-hidden="true"><line x1="0" y1="0" x2="0" y2="0"/><circle r="9"/><circle r="3" class="fill"/></svg>
  <aside class="panel" id="panel" aria-hidden="true"><div class="pbox"><p class="pt"><span>{e(t("pn_t"))}</span><em>{e(t("pn_i"))}</em></p>
   <p class="pw"><i></i>{e(t("pn_w"))}</p>
   <ul><li><span>{e(t("pn_s"))}</span><b style="--w:.86"></b></li><li><span>{e(t("pn_s2"))}</span><b style="--w:.62"></b></li><li><span>{e(t("pn_s3"))}</span><b style="--w:.41"></b></li><li><span>{e(t("pn_s4"))}</span><b style="--w:.2"></b></li></ul></div></aside>
  <div class="final" id="final"><h2 class="sigw">Zonorah<i class="gdot"></i></h2><p class="tag">{e(t("fin_t"))}</p><p class="tag2">{e(t("fin_s"))}</p></div>
  <div class="prog" id="prog"><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i></div>
  <div class="tip" id="tip"></div><div class="ring" id="ring"></div>
 </div>
</section>

<section id="data" class="data" aria-labelledby="dH">
 <div class="dstage"><div class="dhead"><p class="eb rv">{e(t("d_e"))}</p><h2 id="dH" class="rv">{t("d_h")}</h2></div>
  <div class="dnums" id="dnums">{sl}</div><p class="dsrc rv">{e(t("d_src"))}</p></div>
</section>

<section class="mq" aria-label="{e(t("mq1"))}"><p class="eb">{e(t("mq1"))}</p><div class="mq-row"><div class="mq-track">{fuentes}</div></div></section>

<section id="platform" class="plat" aria-labelledby="pH">
 <div class="pstage"><div class="phead"><span class="hz"></span><p class="eb rv">{e(t("p_e"))}</p><h2 id="pH" class="rv">{t("p_h")}</h2><p class="lead rv">{e(t("p_i"))}</p>
  <div class="ctas rv"><a class="btn pri" href="{plat}">{e(x["hero_cta1"])}{flecha}</a><a class="btn" href="{ruta(lang, "method")}">{e(t("cta_how"))}</a></div></div>
  <div class="pcards" id="pcards">{steps}</div></div>
</section>

<section id="lab" class="lab" aria-labelledby="lH">
 <div class="lstage"><div class="ltrack" id="ltrack"><h2 id="lH" class="sr">{e(t("l_e"))}</h2>{cards}</div></div>
</section>

<section class="mq mq2" aria-label="{e(t("mq2"))}"><p class="eb">{e(t("mq2"))}</p><div class="mq-row"><div class="mq-track slow">{campos}</div></div></section>

<section id="start" class="start" aria-labelledby="sH"><span class="hz"></span>
 <p class="eb rv">{e(t("s_e"))}</p><h2 id="sH" class="rv">{t("s_h")}</h2><p class="lead rv">{e(x["free_p"])}</p>
 <div class="ctas rv"><a class="btn pri" href="{plat}">{e(x["hero_cta1"])}{flecha}</a><a class="btn" href="mailto:{EMAIL}">{e(t("s_mail"))}</a></div></section>
</main>

<footer><div class="fin"><a class="brand" href="{ruta(lang, "home")}">Zonorah<i></i></a><div class="fl">{foot}</div><a href="mailto:{EMAIL}">{EMAIL}</a><span>© 2026 Zonorah · {e(x["updated"])} {e(x.get("_fecha", ""))}</span></div></footer>

<script>window.ZCFG={cfg};</script>
<script defer src="/map/world.js"></script><script defer src="/map/stage.js?v=3"></script><script defer src="/map/site.js?v=4"></script>
</body>
</html>
"""
