"""Neuroscience Lab: página propia, en la línea de la portada de primesec.ai (titular partido, cifras, texto que se
ilumina, pestañas gigantes con un busto de mármol por campo, sección fija «ethos · logos · pathos» y cierre con el nombre
enorme), pero con estatuas griegas: la idea es leer la moral y la filosofía de los perfiles de hoy en la era del algoritmo."""
import json
from pathlib import Path
from html import escape as e

TOT = json.loads((Path(__file__).parent / "totales.json").read_text())

L = {
    "kick": ("Neuroscience Lab · For researchers", "Neuroscience Lab · Para investigadores", "Neuroscience Lab · Untuk peneliti"),
    "h1a": ("Know what people think,", "Saber qué piensa la gente,", "Tahu apa yang dipikirkan orang,"),
    "h1b": ("in the age of the algorithm.", "en la era del algoritmo.", "di era algoritma."),
    "lead": ("Philosophy used to happen in the agora. Now it happens on air and in feeds. The laboratory reads the values, moral narratives and arguments of contemporary voices, and the researcher checks every reading.",
             "La filosofía ocurría en el ágora. Ahora ocurre en el aire y en las redes. El laboratorio lee los valores, las narrativas morales y los argumentos de las voces de hoy, y el investigador comprueba cada lectura.",
             "Dulu filsafat terjadi di agora. Kini ia terjadi di udara dan di umpan media. Laboratorium membaca nilai, narasi moral, dan argumen suara masa kini, dan peneliti memeriksa setiap bacaan."),
    "cta": ("Use it in your research", "Úsalo en tu investigación", "Gunakan untuk penelitianmu"),
    "st1": ("radio stations listed", "emisoras de radio listadas", "stasiun radio tercatat"),
    "st2": ("TV channels listed", "canales de TV listados", "kanal TV tercatat"),
    "st3": ("countries covered", "países cubiertos", "negara tercakup"),
    "mq": ("Computational social science", "Ciencias sociales computacionales", "Ilmu sosial komputasional"),
    "val": ("The agora, today", "El ágora, hoy", "Agora, hari ini"),
    "val_k": ("The idea", "La idea", "Gagasan"),
    "val_t": ("Every age has a place where its morals are argued. Ours is the broadcast and the feed, shaped by the algorithm. Zonorah listens to that conversation in {C} countries and measures which values, which stories and which arguments get the airtime.",
              "Cada época tiene un lugar donde se discute su moral. El nuestro es la emisión y el feed, moldeados por el algoritmo. Zonorah escucha esa conversación en {C} países y mide qué valores, qué relatos y qué argumentos reciben el tiempo en el aire.",
              "Setiap zaman punya tempat untuk memperdebatkan moralnya. Tempat kita adalah siaran dan umpan media, yang dibentuk algoritma. Zonorah mendengarkan percakapan itu di {C} negara dan mengukur nilai, kisah, dan argumen mana yang mendapat durasi tayang."),
    "f1": ("Before the algorithm.", "Antes del algoritmo.", "Sebelum algoritma."),
    "f2": ("In the algorithm.", "En el algoritmo.", "Di dalam algoritma."),
    "f3": ("After the algorithm.", "Después del algoritmo.", "Setelah algoritma."),
    "tab_more": ("Read more", "Leer más", "Selengkapnya"),
    "w_h": ("Ethos. Logos. Pathos.", "Ethos. Logos. Pathos.", "Ethos. Logos. Pathos."),
    "w1": ("Ethos", "Ethos", "Ethos"),
    "w1p": ("Who speaks, and which values they stand on. The instrument tags moral narratives in what is broadcast, so a value becomes something you can count.",
            "Quién habla y sobre qué valores se apoya. El instrumento etiqueta las narrativas morales de lo que se emite, de modo que un valor pasa a ser algo que se puede contar.",
            "Siapa yang berbicara dan nilai apa yang dipegangnya. Instrumen menandai narasi moral dalam siaran, sehingga sebuah nilai menjadi sesuatu yang dapat dihitung."),
    "w2": ("Logos", "Logos", "Logos"),
    "w2p": ("What is argued, and how often. Topics, claims and word counts across stations and over time, from transcripts you can read, not from a summary you must trust.",
            "Qué se argumenta y con qué frecuencia. Temas, afirmaciones y conteos de palabras entre emisoras y a lo largo del tiempo, desde transcripciones que se pueden leer, no desde un resumen en el que haya que confiar.",
            "Apa yang diargumentasikan dan seberapa sering. Topik, klaim, dan hitungan kata lintas stasiun dan waktu, dari transkrip yang bisa dibaca, bukan ringkasan yang harus dipercaya."),
    "w3": ("Pathos", "Pathos", "Pathos"),
    "w3p": ("How it is made to feel. Classifications are validated against human annotators and the rules are published, so any reader can verify them.",
            "Cómo se hace sentir. Las clasificaciones se validan con anotadores humanos y las reglas son públicas, de modo que cualquier lector puede verificarlas.",
            "Bagaimana hal itu dibuat terasa. Klasifikasi divalidasi dengan penganotasi manusia dan aturannya dipublikasikan, sehingga setiap pembaca dapat memeriksanya."),
    "end_h": ("Research the conversation of our time.", "Investiga la conversación de nuestro tiempo.", "Teliti percakapan zaman kita."),
    "end_p": ("The Neuroscience Lab is the research side of Zonorah, the audience-intelligence platform for media and advertising teams. Researchers use the same open instrument: write to us about data, validation and collaboration.", "El Neuroscience Lab es el lado de investigación de Zonorah, la plataforma de inteligencia de audiencias para equipos de medios y publicidad. Los investigadores usan el mismo instrumento abierto: escríbenos para datos, validación y colaboración.", "Neuroscience Lab adalah sisi riset Zonorah, platform intelijen audiens untuk tim media dan periklanan. Peneliti memakai instrumen terbuka yang sama: hubungi kami untuk data, validasi, dan kolaborasi."),
    "mail": ("Contact the lab", "Contacta al laboratorio", "Hubungi laboratorium"),
    "nav_cta": ("Get access", "Obtener acceso", "Dapatkan akses"),
}


def _tone(c1, c2):
    return f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/>'


def busto(v: int) -> str:
    """Un busto de mármol (SVG propio) con un accesorio lima distinto en cada variante: auriculares, laurel, rollo, antorcha…"""
    uid = f"m{v}"
    curls = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in (
        (118, 104, 17), (140, 86, 19), (166, 78, 20), (194, 78, 20), (220, 86, 19), (242, 104, 17), (112, 130, 14), (248, 130, 14), (130, 112, 15), (230, 112, 15), (180, 70, 18)))
    acc = {
        0: '<path d="M106 150C100 74 136 44 180 44S260 74 254 150" fill="none" stroke="#9FE870" stroke-width="9" stroke-linecap="round"/><rect x="94" y="140" width="22" height="46" rx="10" fill="#9FE870"/><rect x="244" y="140" width="22" height="46" rx="10" fill="#9FE870"/>',
        1: '<g fill="#9FE870"><ellipse cx="124" cy="82" rx="9" ry="16" transform="rotate(-40 124 82)"/><ellipse cx="138" cy="66" rx="9" ry="16" transform="rotate(-20 138 66)"/><ellipse cx="158" cy="58" rx="9" ry="16" transform="rotate(-6 158 58)"/><ellipse cx="236" cy="82" rx="9" ry="16" transform="rotate(40 236 82)"/><ellipse cx="222" cy="66" rx="9" ry="16" transform="rotate(20 222 66)"/><ellipse cx="202" cy="58" rx="9" ry="16" transform="rotate(6 202 58)"/></g>',
        2: '<rect x="214" y="262" width="92" height="22" rx="11" fill="#9FE870" transform="rotate(-18 214 262)"/><circle cx="302" cy="236" r="12" fill="#6CBF45"/>',
        3: '<path d="M96 150h168" stroke="#9FE870" stroke-width="10" stroke-linecap="round"/><circle cx="180" cy="150" r="10" fill="#9FE870"/>',
        4: '<path d="M70 300c0-70 20-120 40-150" fill="none" stroke="#9FE870" stroke-width="9" stroke-linecap="round"/><path d="M290 300c0-70-20-120-40-150" fill="none" stroke="#9FE870" stroke-width="9" stroke-linecap="round"/>',
        5: '<path d="M180 20l8 22 22 8-22 8-8 22-8-22-22-8 22-8z" fill="#9FE870"/>',
    }[v % 6]
    tilt = (-3, 2, -2, 3, -1, 2)[v % 6]
    return (f'<svg class="bust" viewBox="0 0 360 520" aria-hidden="true" focusable="false"><defs>'
            f'<linearGradient id="{uid}a" x1="0" y1="0" x2="1" y2="1">{_tone("#F3F0E6", "#8E8A7E")}</linearGradient>'
            f'<linearGradient id="{uid}b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".34"/><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient></defs>'
            f'<g transform="rotate({tilt} 180 300)">'
            f'<path d="M60 520c0-120 30-190 120-206 90 16 120 86 120 206z" fill="url(#{uid}a)"/>'
            f'<path d="M92 520c10-96 36-150 88-170M268 520c-10-96-36-150-88-170M180 350v170M138 520c2-70 18-120 42-160M222 520c-2-70-18-120-42-160" fill="none" stroke="#6E6A5F" stroke-opacity=".55" stroke-width="2"/>'
            f'<path d="M150 250h60v66c0 14-14 24-30 24s-30-10-30-24z" fill="url(#{uid}a)"/>'
            f'<ellipse cx="180" cy="168" rx="64" ry="84" fill="url(#{uid}a)"/>'
            f'<g fill="url(#{uid}a)" stroke="#6E6A5F" stroke-opacity=".45" stroke-width="1.5">{curls}</g>'
            f'<path d="M142 148q16-10 30 0M188 148q16-10 30 0M180 156v34q-8 8-6 12h24q2-4-6-12M156 226q24 12 48 0" fill="none" stroke="#5F5B50" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M96 520c0-120 30-190 84-206 54 16 84 86 84 206z" fill="url(#{uid}b)" opacity=".55"/>'
            f'{acc}</g></svg>')


def render(lang, x, head, ruta, app, LAB_URL, EMAIL, FILAS, script_idioma):
    i = {"en": 0, "es": 1, "id": 2}[lang]
    t = lambda k: L[k][i]  # noqa: E731
    fmt = lambda n: f"{n:,}".replace(",", "," if lang == "en" else ".")  # noqa: E731
    plat = app("/platform/")
    nav = [(ruta(lang, d), x["pg_" + d], d == "research") for d in ("research", "studies")] + [(plat, x["n_chat"], False)]
    navh = "".join(f'<a href="{h}"{" class=on" if on else ""}>{e(n)}</a>' for h, n, on in nav)
    langs = "".join(f'<a href="{ruta(l, "research")}"{" aria-current=true" if l == lang else ""} hreflang="{l}">{l.upper()}</a>' for l in ("en", "es", "id"))
    flecha = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
    # pestañas: un campo por pestaña
    pres = FILAS["research"]
    tabs, navt, tl = "", "", []
    for n, pre in enumerate(pres):
        words = x[pre + "m"].split()
        lines = words if len(words) <= 3 else [" ".join(words[:2])] + words[2:]
        first = x[pre + "p"].split(". ")[0].rstrip(".") + "."
        ex = x.get(pre + "x", "")
        link = (f'<a class="btn pri" href="{LAB_URL}" target="_blank" rel="noopener noreferrer">{e(ex)}</a>' if pre == "rr3" and ex else
                (f'<p class="tab-ex">{e(ex)}</p>' if ex else ""))
        tl = "".join(f'<span class="tl"><span>{e(w)}</span></span>' for w in lines)
        tabs += (f'<div class="tab" data-i="{n}"><h3 class="tab-t">{tl}</h3><div class="tab-c"><h4>{e(x[pre + "h"])}</h4><p>{e(first)}</p>{link}</div>'
                 f'<div class="tab-s">{busto(n)}</div></div>')
        navt += f'<button class="tn" type="button" data-i="{n}"><span>{e(x[pre + "m"])}</span><i><b></b></i></button>'
    stats = [(TOT["r"], "st1"), (TOT["t"], "st2"), (TOT["c"], "st3")]
    sh = "".join(f'<div class="nstat"><b data-n="{v}">0</b><span>{e(t(k))}</span></div>' for v, k in stats)
    words = "".join(f"<span>{e(w)}</span> " for w in t("val_t").replace("{C}", fmt(TOT["c"])).split())
    fuentes = "".join(f'<span>{e(s)}</span><i></i>' for s in (x["rr4m"], x["rr5m"], x["rr6m"], "Moral narratives", "Radio Browser", "iptv-org")) * 3
    ww = "".join(f'<div class="wi" data-i="{n}"><p class="wn">( {n} )</p><h3>{e(t(f"w{n}"))}</h3><p class="wp">{e(t(f"w{n}p"))}</p></div>' for n in (1, 2, 3))
    foot = "".join(f'<a href="{ruta(lang, d)}">{e(x["pg_" + d])}</a>' for d in ("research", "studies", "privacy", "terms"))
    return f"""<!doctype html>
<html lang="{lang}" class="open">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{head}
{script_idioma(lang, x)}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..800&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/map/portada.css?v=4"><link rel="stylesheet" href="/map/nlab.css?v=2">
</head>
<body class="nlab">
<header id="hdr"><a class="brand" href="{ruta(lang, "home")}" aria-label="Zonorah">Zonorah<i></i></a>
<nav id="nav" aria-label="Main">{navh}</nav>
<div class="hdr-r"><span class="lang">{langs}</span><a class="pill" href="{plat}">{e(t("nav_cta"))}</a><button id="bur" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i><i></i></button></div></header>
<main>
<section class="nh" aria-labelledby="nT"><div class="ngrid" aria-hidden="true"></div>
 <div class="nh-in"><p class="eb nr">{e(t("kick"))}</p>
  <h1 id="nT"><span class="nl"><span>{e(t("h1a"))}</span></span><span class="nl r"><span><em>{e(t("h1b"))}</em></span></span></h1>
  <div class="nh-c nr"><p>{e(t("lead"))}</p><a class="btn pri" href="{ruta(lang, "studies")}">{e(t("cta"))}{flecha}</a></div>
  <div class="nh-s" aria-hidden="true">{busto(0)}</div></div>
 <div class="nstats" id="nstats">{sh}</div></section>
<section class="mq nmq" aria-hidden="true"><div class="mq-row"><div class="mq-track">{fuentes}</div></div></section>
<section class="nfill" id="nfill" aria-label="{e(t("f1"))} {e(t("f2"))} {e(t("f3"))}"><div class="nfill-st">{"".join(f'<p class="nfl" aria-hidden="true"><span class="b">{e(t(k))}</span><span class="f">{e(t(k))}</span></p>' for k in ("f1","f2","f3"))}</div></section>
<section class="nval" aria-labelledby="vH"><p class="eb">{e(t("val_k"))}</p><h2 id="vH" class="sr">{e(t("val"))}</h2><p class="nval-t" id="nval">{words}</p></section>
<section class="ntabs" id="ntabs" aria-label="{e(x["rs_h"])}"><div class="ntabs-st"><div class="ngrid" aria-hidden="true"></div>{tabs}<div class="tnav">{navt}</div></div></section>
<section class="nwhy" id="nwhy" aria-labelledby="wH"><div class="nwhy-st"><h2 id="wH" class="nwhy-h">{e(t("w_h"))}</h2>
 <div class="nwhy-g"><div class="nwhy-s" aria-hidden="true">{busto(1)}{busto(4).replace('class="bust"', 'class="bust b2"')}</div><div class="nwhy-l">{ww}</div></div></div></section>
<section class="nend"><div class="nend-w" aria-hidden="true">Zonorah</div><div class="nend-c"><h2>{e(t("end_h"))}</h2><p>{e(t("end_p"))}</p>
 <div class="ctas"><a class="btn pri" href="mailto:{EMAIL}">{e(t("mail"))}{flecha}</a><a class="btn" href="{plat}">{e(x["hero_cta1"])}</a></div></div></section>
</main>
<footer><div class="fin"><a class="brand" href="{ruta(lang, "home")}">Zonorah<i></i></a><div class="fl">{foot}</div><a href="mailto:{EMAIL}">{EMAIL}</a><span>© 2026 Zonorah · {e(x["updated"])} {e(x.get("_fecha", ""))}</span></div></footer>
<script defer src="/map/nlab.js?v=2"></script>
</body>
</html>
"""
