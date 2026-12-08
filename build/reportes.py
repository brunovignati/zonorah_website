"""Reports: misma estructura y textos que la página anterior, con el aspecto oscuro de la portada y del Neuroscience Lab.

Parte del HTML ya generado por la plantilla (así ningún texto se reescribe) y lo recoloca en el marco nuevo.
"""
import re
from html import escape as e

import laboratorio


def _txt(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def _sec(old: str, id_: str) -> str:
    m = re.search(r'<section[^>]*id="%s".*?</section>' % id_, old, re.S)
    if not m:
        raise SystemExit(f"reportes: falta la sección {id_}")
    return m.group(0)


def cuerpo(old: str) -> str:
    inf, cas, pre, faq, dem = (_sec(old, i) for i in ("informes", "casos", "precios", "faq-lista", "demo"))
    h1 = _txt(re.search(r"<h1[^>]*>(.*?)</h1>", inf, re.S).group(1))
    meta = _txt(re.search(r'<p class="mono inf-meta"[^>]*>(.*?)</p>', inf, re.S).group(1))
    cards = ""
    for m in re.finditer(r'<a class="inf" href="([^"]+)"[^>]*data-cursor="([^"]*)">.*?<img class="inf-page" src="([^"]+)"[^>]*alt="([^"]*)".*?<h3>(.*?)</h3>\s*<span class="mono inf-data">(.*?)</span><span class="inf-bajar">(.*?)</span>', inf, re.S):
        href, _, img, alt, h3, dat, baj = m.groups()
        baj = _txt(baj); dat = _txt(dat); h3 = _txt(h3)
        cards += (f'<a class="rc" href="{href}" target="_blank" rel="noopener"><span class="rc-img"><img src="{img}" width="560" height="792" loading="lazy" decoding="async" alt="{alt}"></span>'
                  f'<span class="rc-b"><h3>{h3}</h3><span class="rc-d">{dat}</span><span class="rc-g">{baj}</span></span></a>')
    # instrumento
    h2c = _txt(re.search(r"<h2[^>]*>(.*?)</h2>", cas, re.S).group(1))
    leadc = _txt(re.search(r'<p class="lead"[^>]*>(.*?)</p>', cas, re.S).group(1))
    filas = ""
    for m in re.finditer(r'<article class="caso"[^>]*>\s*<span class="mono">(.*?)</span>\s*<h3>(.*?)</h3>\s*<div><p>(.*?)</p>(?:<span class="ex">(.*?)</span>)?', cas, re.S):
        k, t, p, ex = m.groups()
        filas += f'<div class="rr"><span class="rk">{k}</span><h3>{t}</h3><div><p>{p}</p>{f"<p class=rx>{ex}</p>" if ex else ""}</div></div>'
    # acceso
    h2p = _txt(re.search(r"<h2[^>]*>(.*?)</h2>", pre, re.S).group(1))
    leadp = _txt(re.search(r'<p class="lead"[^>]*>(.*?)</p>', pre, re.S).group(1))
    planes = ""
    for m in re.finditer(r'<article class="plan( pro)?">(.*?)</article>', pre, re.S):
        pro, cuerpo_ = m.groups()
        nombre = _txt(re.search(r'<div class="mono"><span>(.*?)</span>', cuerpo_, re.S).group(1))
        tag = re.search(r'<span class="tag">(.*?)</span>', cuerpo_)
        precio = _txt(re.search(r'<div class="price">(.*?)</div>', cuerpo_, re.S).group(1))
        body = _txt(re.search(r'<p class="body">(.*?)</p>', cuerpo_, re.S).group(1))
        lis = "".join(f"<li>{_txt(li)}</li>" for li in re.findall(r"<li>(.*?)</li>", cuerpo_, re.S))
        cta = re.search(r'<a class="btn[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', cuerpo_, re.S)
        planes += (f'<article class="rp{" pro" if pro else ""}"><div class="rp-h"><span>{nombre}</span>{f"<em>{tag.group(1)}</em>" if tag else ""}</div>'
                   f'<div class="rp-p">{precio}</div><p>{body}</p><ul>{lis}</ul><a class="btn{" pri" if pro else ""}" href="{cta.group(1)}">{_txt(cta.group(2))}</a></article>')
    fp = re.search(r'<div class="free-plan"[^>]*><div><h3>(.*?)</h3><p>(.*?)</p></div><a class="btn[^"]*" href="([^"]+)"[^>]*>(.*?)</a></div>', pre, re.S)
    free = (f'<div class="rfree"><div><h3>{fp.group(1)}</h3><p>{fp.group(2)}</p></div><a class="btn pri" href="{fp.group(3)}">{_txt(fp.group(4))}</a></div>') if fp else ""
    nota = re.search(r'</div></div><p class="lead" style="[^"]*"[^>]*>(.*?)</p>', pre, re.S)
    notap = f'<p class="rnote">{nota.group(1).replace(" style=\"text-decoration:underline\"", "")}</p>' if nota else ""
    # preguntas
    h2f = _txt(re.search(r"<h2[^>]*>(.*?)</h2>", faq, re.S).group(1))
    preg = ""
    for m in re.finditer(r'<article class="caso">\s*<span class="mono">(.*?)</span>\s*<h3>(.*?)</h3>\s*<div><p>(.*?)</p>', faq, re.S):
        preg += f'<details class="rq"><summary><span>{m.group(1)}</span><h3>{m.group(2)}</h3><i aria-hidden="true"></i></summary><p>{m.group(3)}</p></details>'
    # contacto
    h2d = _txt(re.search(r"<h2[^>]*>(.*?)</h2>", dem, re.S).group(1))
    leadd = _txt(re.search(r'<p class="lead"[^>]*>(.*?)</p>', dem, re.S).group(1))
    acts = "".join(f'<a class="btn{" pri" if i == 0 else ""}" href="{h}">{_txt(t)}</a>' for i, (h, t) in enumerate(re.findall(r'<a class="btn[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', re.search(r'<div class="demo-actions".*?</div>', dem, re.S).group(0), re.S)))
    form = re.search(r'<form class="demo-form".*?</form>', dem, re.S).group(0)
    form = re.sub(r'<form class="demo-form" id="demoForm"', '<form class="rform" id="demoForm"', form)
    form = re.sub(r' class="btn btn-lime"', ' class="btn pri"', form)
    nota2 = _txt(re.search(r'<p class="mono demo-note"[^>]*>(.*?)</p>', dem, re.S).group(1))
    return f"""<section class="rh"><div class="ngrid" aria-hidden="true"></div><div class="rh-in"><h1><span class="nl"><span>{e(h1)}</span></span></h1><p class="rh-m">{e(meta)}</p></div></section>
<section class="rg" id="informes"><div class="rg-in">{cards}</div></section>
<section class="rs" id="casos"><div class="rs-in"><div class="rs-h"><h2>{e(h2c)}</h2><p>{e(leadc)}</p></div><div class="rs-l">{filas}</div></div></section>
<section class="rs" id="precios"><div class="rs-in"><div class="rs-h"><h2>{e(h2p)}</h2><p>{e(leadp)}</p></div><div class="rps">{planes}</div>{free}{notap}</div></section>
<section class="rs" id="faq-lista"><div class="rs-in"><div class="rs-h"><h2>{e(h2f)}</h2></div><div class="rqs">{preg}</div></div></section>
<section class="rs rd" id="demo"><div class="rs-in"><div class="rs-h"><h2>{e(h2d)}</h2><p>{e(leadd)}</p></div><div class="rd-b"><div class="ctas">{acts}</div>{form}<p class="rx">{e(nota2)}</p></div></div></section>"""


def nuevo(lang, old, x, head, ruta, app, LAB_URL, EMAIL, FILAS, script_idioma):
    return laboratorio.render(lang, x, head, ruta, app, LAB_URL, EMAIL, FILAS, script_idioma, pg="studies", cuerpo=cuerpo(old))
