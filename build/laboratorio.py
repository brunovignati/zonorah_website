"""Neuroscience Lab: página propia, en la línea de la portada de primesec.ai (titular partido, cifras, texto que se
ilumina, pestañas gigantes con un busto de mármol por campo, sección fija «ethos · logos · pathos» y cierre con el nombre
enorme), pero con estatuas griegas: la idea es leer la moral y la filosofía de los perfiles de hoy en la era del algoritmo."""
import json
from pathlib import Path
from html import escape as e

TOT = json.loads((Path(__file__).parent / "totales.json").read_text())

L = {
    "kick": ("Neuroscience Lab · For researchers", "Neuroscience Lab · Para investigadores", "Neuroscience Lab · Untuk peneliti"),
    "h1a": ('Broadcast media,',
        'Los medios,',
        'Media siaran,'),
    "h1b": ('as data.',
        'hechos datos.',
        'menjadi data.'),
    "lead": ('Zonorah was developed for academic research and has been used for that purpose from the start. The instrument produces the recordings, the transcripts, the identification of topics, the longitudinal counts and the classification of narratives.',
        'Zonorah se desarrolló para la investigación académica y se ha empleado con ese fin desde el principio. El instrumento aporta las grabaciones, las transcripciones, la identificación de temas, los conteos longitudinales y la clasificación de narrativas.',
        'Zonorah dikembangkan untuk riset akademik dan dipakai untuk tujuan itu sejak awal. Instrumen menghasilkan rekaman, transkrip, identifikasi topik, hitungan longitudinal, dan klasifikasi narasi.'),
    "cta": ('See the reports',
        'Ver los informes',
        'Lihat laporan'),
    "st1": ("radio stations listed", "emisoras de radio listadas", "stasiun radio tercatat"),
    "st2": ("TV channels listed", "canales de TV listados", "kanal TV tercatat"),
    "st3": ("countries covered", "países cubiertos", "negara tercakup"),
    "mq": ("Computational social science", "Ciencias sociales computacionales", "Ilmu sosial komputasional"),
    "val": ('How the figures are made',
        'Cómo se hacen las cifras',
        'Bagaimana angka dibuat'),
    "val_k": ('Method',
        'Método',
        'Metode'),
    "val_t": ('Every figure is minutes on air per 100 hours recorded. The comparator, the charts, the CSV files and the El Niño index follow rules that are published and fixed, so that any reader can verify them.',
        'Toda cifra son minutos al aire por cada 100 horas grabadas. El comparador, los gráficos, los archivos CSV y el índice de El Niño siguen reglas publicadas y fijas, de modo que cualquier lector puede verificarlas.',
        'Setiap angka adalah menit siaran per 100 jam rekaman. Pembanding, grafik, berkas CSV, dan indeks El Niño mengikuti aturan yang dipublikasikan dan tetap, sehingga setiap pembaca dapat memeriksanya.'),
    "f1": ('Record.',
        'Grabar.',
        'Merekam.'),
    "f2": ('Transcribe.',
        'Transcribir.',
        'Mentranskripsi.'),
    "f3": ('Count.',
        'Contar.',
        'Menghitung.'),
    "tab_more": ("Read more", "Leer más", "Selengkapnya"),
    "w_h": ('What each side does',
        'Qué hace cada parte',
        'Peran masing-masing'),
    "w1": ('The instrument',
        'El instrumento',
        'Instrumen'),
    "w1p": ('Recordings, transcripts, identification of topics, longitudinal counts and classification of narratives.',
        'Las grabaciones, las transcripciones, la identificación de temas, los conteos longitudinales y la clasificación de narrativas.',
        'Rekaman, transkrip, identifikasi topik, hitungan longitudinal, dan klasifikasi narasi.'),
    "w2": ('The researcher',
        'El investigador',
        'Peneliti'),
    "w2p": ('Formulates the hypotheses, validates the classifications against human annotators and applies suitable statistical methods.',
        'Formula las hipótesis, valida las clasificaciones con anotadores humanos y aplica métodos estadísticos adecuados.',
        'Merumuskan hipotesis, memvalidasi klasifikasi dengan penganotasi manusia, dan menerapkan metode statistik yang sesuai.'),
    "w3": ('The limit',
        'El límite',
        'Batasnya'),
    "w3p": ('What the media say does not permit inferences about what a population thinks. By itself, Zonorah does not measure emotions or mental processes.',
        'Lo que dicen los medios no autoriza inferencias sobre lo que piensa una población. Por sí sola, Zonorah no mide emociones ni procesos mentales.',
        'Apa yang dikatakan media tidak memungkinkan inferensi tentang apa yang dipikirkan suatu populasi. Dengan sendirinya, Zonorah tidak mengukur emosi atau proses mental.'),
    "end_h": ('Research with Zonorah.',
        'Investiga con Zonorah.',
        'Meneliti dengan Zonorah.'),
    "end_p": ('Access is open to researchers, teachers, journalists and organisations, who may subscribe to a plan. The free plan covers one source and one hour of listening per week.',
        'El acceso está abierto a investigadores, docentes, periodistas y organizaciones, que pueden suscribirse a un plan. El plan gratuito comprende un medio y una hora de escucha por semana.',
        'Aksesnya terbuka bagi peneliti, pengajar, jurnalis, dan organisasi, yang dapat berlangganan salah satu paket. Paket gratis mencakup satu sumber dan satu jam pemantauan per minggu.'),
    "mail": ('Write to us',
        'Escríbenos',
        'Hubungi kami'),
    "nav_cta": ("Get access", "Obtener acceso", "Dapatkan akses"),
}


def _tone(c1, c2):
    return f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/>'


def imagen(slot: str, v: int) -> str:
    """Imagen real si existe en public/map/lab/<slot>.(webp|png|avif|jpg) (mármol con recorte transparente); si no, el busto SVG."""
    base = Path(__file__).parent.parent / "public" / "map" / "lab"
    for ext in ("webp", "avif", "png", "jpg"):
        if (base / f"{slot}.{ext}").exists():
            return f'<img class="bust photo" src="/map/lab/{slot}.{ext}" alt="" loading="lazy" decoding="async">'
    return busto(v)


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


def render(lang, x, head, ruta, app, LAB_URL, EMAIL, FILAS, script_idioma, pg="research", cuerpo=None):
    i = {"en": 0, "es": 1, "id": 2}[lang]
    t = lambda k: L[k][i]  # noqa: E731
    fmt = lambda n: f"{n:,}".replace(",", "," if lang == "en" else ".")  # noqa: E731
    plat = app("/platform/")
    nav = [(ruta(lang, d), x["pg_" + d], d == pg) for d in ("research", "studies")] + [(plat, x["n_chat"], False)]
    navh = "".join(f'<a href="{h}"{" class=on" if on else ""}>{e(n)}</a>' for h, n, on in nav)
    langs = "".join(f'<a href="{ruta(l, pg)}"{" aria-current=true" if l == lang else ""} hreflang="{l}">{l.upper()}</a>' for l in ("en", "es", "id"))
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
                 f'<div class="tab-s">{imagen(f"tab{n}", n)}</div></div>')
        navt += f'<button class="tn" type="button" data-i="{n}"><span>{e(x[pre + "m"])}</span><i><b></b></i></button>'
    stats = [(TOT["r"], "st1"), (TOT["t"], "st2"), (TOT["c"], "st3")]
    sh = "".join(f'<div class="nstat"><b data-n="{v}">0</b><span>{e(t(k))}</span></div>' for v, k in stats)
    words = "".join(f"<span>{e(w)}</span> " for w in t("val_t").replace("{C}", fmt(TOT["c"])).split())
    fuentes = "".join(f'<span>{e(s)}</span><i></i>' for s in (x["rr4m"], x["rr5m"], x["rr6m"], "Moral narratives")) * 3
    ww = "".join(f'<div class="wi" data-i="{n}"><h3>{e(t(f"w{n}"))}</h3><p class="wp">{e(t(f"w{n}p"))}</p></div>' for n in (1, 2, 3))
    foot = "".join(f'<a href="{ruta(lang, d)}">{e(x["pg_" + d])}</a>' for d in ("research", "studies", "privacy", "terms"))
    out = f"""<!doctype html>
<html lang="{lang}" class="open">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{head}
{script_idioma(lang, x)}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..800&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/map/portada.css?v=4"><link rel="stylesheet" href="/map/nlab.css?v=3">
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
  <div class="nh-s" aria-hidden="true">{imagen("hero", 0)}</div></div>
 <div class="nstats" id="nstats">{sh}</div></section>
<section class="mq nmq" aria-hidden="true"><div class="mq-row"><div class="mq-track">{fuentes}</div></div></section>
<section class="nfill" id="nfill" aria-label="{e(t("f1"))} {e(t("f2"))} {e(t("f3"))}"><div class="nfill-st">{"".join(f'<p class="nfl" aria-hidden="true"><span class="b">{e(t(k))}</span><span class="f">{e(t(k))}</span></p>' for k in ("f1","f2","f3"))}</div></section>
<section class="nval" aria-labelledby="vH"><p class="eb">{e(t("val_k"))}</p><h2 id="vH" class="sr">{e(t("val"))}</h2><p class="nval-t" id="nval">{words}</p></section>
<section class="ntabs" id="ntabs" aria-label="{e(x["rs_h"])}"><div class="ntabs-st"><div class="ngrid" aria-hidden="true"></div>{tabs}<div class="tnav">{navt}</div></div></section>
<section class="nwhy" id="nwhy" aria-labelledby="wH"><div class="nwhy-st"><h2 id="wH" class="nwhy-h">{e(t("w_h"))}</h2>
 <div class="nwhy-g"><div class="nwhy-s" aria-hidden="true">{imagen("why1", 1)}{imagen("why2", 4).replace('class="bust', 'class="bust b2', 1)}</div><div class="nwhy-l">{ww}</div></div></div></section>
<section class="nend"><div class="nend-w" aria-hidden="true">Zonorah</div><div class="nend-c"><h2>{e(t("end_h"))}</h2><p>{e(t("end_p"))}</p>
 <div class="ctas"><a class="btn pri" href="mailto:{EMAIL}">{e(t("mail"))}{flecha}</a><a class="btn" href="{plat}">{e(x["hero_cta1"])}</a></div></div></section>
</main>
<footer><div class="fin"><a class="brand" href="{ruta(lang, "home")}">Zonorah<i></i></a><div class="fl">{foot}</div><a href="mailto:{EMAIL}">{EMAIL}</a><span>© 2026 Zonorah · {e(x["updated"])} {e(x.get("_fecha", ""))}</span></div></footer>
<script defer src="/map/nlab.js?v=3"></script>
<script type="importmap">{{"imports":{{"three":"/map/vendor/three.module.min.js"}}}}</script>
<script type="module" src="/map/n3d.js?v=2"></script>
</body>
</html>
"""
    if cuerpo is not None:   # otra página con el mismo marco (cabecera, pie, estilos)
        a, b = out.index("<main>") + 6, out.index("</main>")
        out = out[:a] + "\n" + cuerpo + "\n" + out[b:]
        out = out.replace('<script defer src="/map/nlab.js?v=3"></script>', '<script defer src="/map/nrep.js?v=2"></script>')
        out = out.replace('<link rel="stylesheet" href="/map/nlab.css?v=3">', '<link rel="stylesheet" href="/map/nlab.css?v=3"><link rel="stylesheet" href="/map/nrep.css?v=6">')
        out = out.replace('<body class="nlab">', '<body class="nlab nrep">')
        out = out.replace('<script type="importmap">{"imports":{"three":"/map/vendor/three.module.min.js"}}</script>\n<script type="module" src="/map/n3d.js?v=2"></script>\n', '')
    return out
