#!/usr/bin/env python3
"""Arma el sitio de La Señora de los Cupones a partir de sitio/cupones.json.
Uso:  python3 build.py            (escribe las páginas, sitemap y robots en sitio/)
Cambiá SITE_URL cuando tengas el dominio definitivo y volvé a correrlo."""
import json, html, datetime as dt, pathlib, sys
from urllib.parse import urlparse

SITE_URL = "https://vickol.com.ar/senoradecupones"   # <- dirección definitiva (sin barra final)
NOMBRE = "La Señora de los Cupones"
IG = "https://www.instagram.com/senoradecupones/"
WA = "https://chat.whatsapp.com/IfDl42gg2v6GVo9RfCVNWb"
PERFIL = "https://www.mercadolibre.com.ar/social/vickol_coria"
COLORES = ['#e11d5c', '#10967a', '#f57c00', '#2563eb', '#7c3aed', '#08a0b4', '#d97706']
AR = dt.timezone(dt.timedelta(hours=-3))
BASE = urlparse(SITE_URL).path.rstrip("/") + "/"
RAIZ = pathlib.Path(__file__).resolve().parent
MESES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]

e = lambda s: html.escape(str(s if s is not None else ""), quote=True)
pesos = lambda n: "$" + f"{int(n):,}".replace(",", ".")
def parse(s): return dt.datetime.fromisoformat(s) if s else None
def fecha(s): d = parse(s).astimezone(AR); return d.strftime("%d/%m, %H:%M") + " hs"

datos = json.loads((RAIZ / "cupones.json").read_text(encoding="utf-8"))
AHORA = dt.datetime.now(AR)
ACT = parse(datos["actualizado"]).astimezone(AR)
MES = f"{MESES[ACT.month-1]} {ACT.year}"

def vencido(c): return c["estado"] == "vencido" or (c.get("vence") and parse(c["vence"]) < AHORA)
CUP = datos["cupones"]
VIG = sorted([c for c in CUP if not vencido(c)], key=lambda c: c["estado"] != "verificado")
VEN = [c for c in CUP if vencido(c)]

ICON = {
 "wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.6 14.2c-.2.7-1.4 1.3-2 1.4-.5.1-1.2.1-1.9-.1a17 17 0 0 1-1.7-.6 13 13 0 0 1-5-4.4 5.7 5.7 0 0 1-1.2-3 3.3 3.3 0 0 1 1-2.5 1.1 1.1 0 0 1 .8-.4h.6c.2 0 .4 0 .7.5l1 2.3a.6.6 0 0 1 0 .6l-.4.6-.5.5c-.2.2-.3.4-.1.7a9 9 0 0 0 1.7 2.1 8.2 8.2 0 0 0 2.4 1.5c.3.2.5.1.7-.1l1-1.2c.2-.3.4-.3.7-.2l2.2 1c.3.2.5.3.6.4.1.2.1.9-.1 1.6Z"/></svg>',
 "ig": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
}
LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="#f43f5e"/><stop offset=".5" stop-color="#f97316"/><stop offset="1" stop-color="#facc15"/></linearGradient></defs><path d="M4 10a4 4 0 0 1 4-4h24a4 4 0 0 1 4 4v5a5 5 0 0 0 0 10v5a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4v-5a5 5 0 0 0 0-10Z" fill="url(#lg)"/><text x="20" y="25.5" text-anchor="middle" font-family="Inter,Arial" font-weight="900" font-size="14" fill="#16162e">%</text></svg>'

def card(c, i):
    x = vencido(c)
    est = ("x", "Vencido") if x else (("v", "✓ Verificado") if c["estado"] == "verificado" else ("s", "Sin verificar"))
    if not c.get("vence"): vt = "Sin fecha informada"
    elif x: vt = "Vencido"
    else: vt = fecha(c["vence"])
    tope = pesos(c["tope"]) if c.get("tope") else ("No aplica" if c["tipo"] == "monto" else "No informado")
    nota = f'<div class="src">{e(c["nota"])}</div>' if c.get("nota") else ""
    go = "" if x else f'<a class="btn ml go" href="{e(c.get("link") or PERFIL)}" target="_blank" rel="sponsored noopener">Usar en Mercado Libre</a>'
    sv = " sv" if c["estado"] == "sin_verificar" and not x else ""
    return f'''<article class="cup{sv}" style="--c:{COLORES[i % len(COLORES)]}" data-tipo="{e(c["tipo"])}" data-estado="{e(c["estado"])}">
<div class="tk"><span class="est {est[0]}">{est[1]}</span><div class="val">{e(c["titulo"])}</div><div class="ap">{e(c["aplica"])}</div></div>
<div class="bd"><div class="code"><span>{e(c["codigo"])}</span><button type="button" data-copiar="{e(c["codigo"])}" aria-label="Copiar el código {e(c["codigo"])}">Copiar</button></div>
<dl class="dl"><dt>Compra mínima</dt><dd>{pesos(c["minimo"]) if c.get("minimo") else "No informada"}</dd><dt>Tope</dt><dd>{tope}</dd><dt>Vence</dt><dd>{e(vt)}</dd></dl>
{nota}<div class="src">Fuente: {e(c["fuente"])} · encontrado {e(fecha(c["encontrado"]))}</div>
{go}</div></article>'''

def filtrar(f):
    if f == "monto": return [c for c in VIG if c["tipo"] == "monto"]
    if f == "porcentaje": return [c for c in VIG if c["tipo"] == "porcentaje"]
    if f == "categoria": return [c for c in VIG if "todo mercado libre" not in c["aplica"].lower()]
    return VIG

FAQ = [
 ("¿Cómo uso un cupón de Mercado Libre?", "Copiá el código desde esta página, armá tu compra en Mercado Libre y, en el paso de pago, buscá la opción para agregar o ingresar un cupón. Pegás el código y el descuento se descuenta del total si cumplís las condiciones."),
 ("¿Qué quiere decir “Verificado” y “Sin verificar”?", "Verificado: lo vimos en la fuente oficial de Mercado Libre o en al menos dos fuentes distintas con vigencia del día. Sin verificar: apareció en una sola fuente; puede funcionar, pero conviene probarlo antes de contar con el descuento."),
 ("¿Por qué no me toma el cupón?", "Los motivos más comunes son no llegar a la compra mínima, que el producto no esté en las categorías del cupón, que el cupón ya se haya agotado o vencido, o que tu cuenta ya lo haya usado. Revisá las condiciones de cada tarjeta."),
 ("¿Qué es el tope de un cupón?", "En los cupones de porcentaje, el tope es el máximo de plata que te descuentan. Por ejemplo, un 20% con tope de $25.000 nunca te descuenta más de $25.000, aunque tu compra sea muy grande."),
 ("¿Cada cuánto se actualizan los cupones?", "Revisamos cupones nuevos de Mercado Libre una vez por hora y sacamos los vencidos. Arriba de la lista ves la hora de la última actualización."),
 ("¿Puedo usar dos cupones en la misma compra?", "En general Mercado Libre permite un cupón por compra. Algunos cupones de Mercado Pago pagando con dinero en cuenta se suman aparte, pero depende de las condiciones de cada uno."),
 ("¿Esta página es de Mercado Libre?", "No. La Señora de los Cupones es un sitio independiente que junta cupones públicos. Algunos enlaces son de afiliada: si comprás por ahí, podemos ganar una comisión sin costo extra para vos."),
]

DIA = ACT.strftime("%d/%m")
HORA = ACT.strftime("%H:%M")
def tope_txt(lst):
    montos = [c["valor"] for c in lst if c["tipo"] == "monto"]
    pcts = [c["valor"] for c in lst if c["tipo"] == "porcentaje"]
    if montos: return f"hasta {pesos(max(montos))} OFF"
    if pcts: return f"hasta {max(pcts)}% OFF"
    return ""
def n_txt(n): return f"{n} vigente" if n == 1 else f"{n} vigentes"
def titulo(base, lst):
    partes = [x for x in (tope_txt(lst), n_txt(len(lst))) if x]
    return f"{base} hoy {DIA}: " + ", ".join(partes)
def desc(que, lst, extra):
    return f"{len(lst)} {que} vigentes hoy {DIA}, revisados cada hora (última revisión {HORA} hs). {extra}"

PAGINAS = {
 "": dict(f="todos", h1=f"Cupones de Mercado Libre de hoy", t=titulo("Cupones Mercado Libre", VIG),
          d=desc("cupones de Mercado Libre Argentina", VIG, "Verificados y sin verificar, con compra mínima, tope y vencimiento. Copiá el código y ahorrá."),
          intro="Todos los cupones vigentes de Mercado Libre Argentina, revisados cada hora. Copiá el código y pegalo al pagar."),
 "cupones-monto-fijo/": dict(f="monto", h1="Cupones de Mercado Libre de monto fijo", t=titulo("Cupones Mercado Libre de $ OFF", filtrar("monto")),
          d=desc("cupones de Mercado Libre con descuento en pesos", filtrar("monto"), "Con su compra mínima y vencimiento."),
          intro="Cupones que te descuentan una cantidad fija de pesos. Te sirven sobre todo en compras grandes que pasan la compra mínima."),
 "cupones-porcentaje/": dict(f="porcentaje", h1="Cupones de Mercado Libre con porcentaje de descuento", t=titulo("Cupones Mercado Libre de % OFF", filtrar("porcentaje")),
          d=desc("cupones de Mercado Libre con porcentaje de descuento", filtrar("porcentaje"), "Con su tope y categorías."),
          intro="Cupones que descuentan un porcentaje del total hasta un tope. Fijate el tope: pasado ese número, el descuento ya no crece."),
 "cupones-por-categoria/": dict(f="categoria", h1="Cupones de Mercado Libre por categoría", t=titulo("Cupones Mercado Libre por categoría", filtrar("categoria")),
          d=desc("cupones de Mercado Libre para categorías puntuales", filtrar("categoria"), "Nintendo, autos, motos, servicios y más."),
          intro="Cupones que valen solo para algunos productos o categorías. Revisá que lo que comprás entre en la categoría."),
}

def head(path, t, d, ld):
    url = SITE_URL + "/" + path
    return f'''<!DOCTYPE html>
<html lang="es-AR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(t)}</title>
<meta name="claude:search" content="Sitio de cupones de descuento de Mercado Libre Argentina con fondo oscuro, título en degradé y tarjetas de colores. Cada cupón muestra el código para copiar, la compra mínima, el tope, el vencimiento y si está verificado. Tiene filtros, buscador y una calculadora de ahorro, como un agregador de cupones.">
<meta name="description" content="{e(d)}">
<link rel="canonical" href="{e(url)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#16162e">
<meta property="og:type" content="website"><meta property="og:locale" content="es_AR"><meta property="og:site_name" content="{NOMBRE}">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{SITE_URL}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(t)}"><meta name="twitter:description" content="{e(d)}"><meta name="twitter:image" content="{SITE_URL}/assets/og.png">
<link rel="icon" href="{'../' * path.count('/')}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{'../' * path.count('/')}assets/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{'../' * path.count('/')}assets/estilo.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>'''

def nav(path, b):
    items = [("", "Todos"), ("cupones-monto-fijo/", "$ OFF"), ("cupones-porcentaje/", "% OFF"), ("cupones-por-categoria/", "Por categoría"), ("como-usar-cupones-mercado-libre/", "Cómo usarlos"), ("tienda/", "Tienda")]
    links = "".join(f'<a href="{b}{p}"{" aria-current=\"page\"" if p == path else ""}>{n}</a>' for p, n in items)
    return f'''<header class="top"><div class="w"><a class="logo" href="{b}">{LOGO}<span>La Señora<br>de los Cupones</span></a><nav class="nav" aria-label="Secciones">{links}</nav></div></header>'''

def social_btns():
    return f'<a class="btn wa" href="{WA}" target="_blank" rel="noopener">{ICON["wa"]}Comunidad de WhatsApp</a><a class="btn ig" href="{IG}" target="_blank" rel="noopener">{ICON["ig"]}@senoradecupones</a>'

def pie(b):
    return f'''<footer><div class="w">
<nav aria-label="Pie"><a href="{b}">Cupones de hoy</a><a href="{b}cupones-monto-fijo/">Cupones $ OFF</a><a href="{b}cupones-porcentaje/">Cupones % OFF</a><a href="{b}cupones-por-categoria/">Por categoría</a><a href="{b}como-usar-cupones-mercado-libre/">Cómo usar cupones</a><a href="{b}tienda/">Tienda</a><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="{PERFIL}" target="_blank" rel="sponsored noopener">Mis recomendados en Mercado Libre</a></nav>
<p>La Señora de los Cupones es un sitio independiente y no pertenece a Mercado Libre. Los cupones dependen de las condiciones de Mercado Libre y pueden agotarse o cambiar sin aviso. Algunos enlaces son de afiliada: si comprás por ahí, podemos ganar una comisión sin costo extra para vos.</p>
<p>© {ACT.year} La Señora de los Cupones · @senoradecupones</p></div></footer>
<div class="dock">{social_btns()}</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{b}assets/app.js" defer></script>
</body></html>'''

def offers_ld(lst):
    return {"@type": "ItemList", "name": "Cupones de Mercado Libre vigentes", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Offer", "name": f'Cupón {c["codigo"]}: {c["titulo"]} en Mercado Libre',
          "description": f'{c["titulo"]} en {c["aplica"]}' + (f', compra mínima {pesos(c["minimo"])}' if c.get("minimo") else "") + (f', tope {pesos(c["tope"])}' if c.get("tope") else ""),
          "seller": {"@type": "Organization", "name": "Mercado Libre"}, "url": SITE_URL + "/", **({"validThrough": c["vence"]} if c.get("vence") else {})}}
        for i, c in enumerate(lst)]}

def faq_ld(): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

def faq_html(): return "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)

def crumbs(b, nombre): return f'<div class="crumbs w"><a href="{b}">Inicio</a> › {e(nombre)}</div>'

def bread_ld(path, nombre): return {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITE_URL + "/"},
    {"@type": "ListItem", "position": 2, "name": nombre, "item": SITE_URL + "/" + path}]}

def pagina_cupones(path, cfg):
    b = "../" * path.count("/")
    lst = filtrar(cfg["f"])
    graph = [offers_ld(lst)]
    if path == "":
        graph += [{"@type": "WebSite", "name": NOMBRE, "url": SITE_URL + "/", "inLanguage": "es-AR"},
                  {"@type": "Organization", "name": NOMBRE, "url": SITE_URL + "/", "logo": SITE_URL + "/assets/og.png", "sameAs": [IG]}, faq_ld()]
    else:
        graph.append(bread_ld(path, cfg["h1"]))
    ld = {"@context": "https://schema.org", "@graph": graph}
    chips = [("todos", "Todos"), ("verificado", "✓ Verificados"), ("sin_verificar", "Sin verificar"), ("monto", "$ OFF"), ("porcentaje", "% OFF"), ("categoria", "Por categoría")]
    chips_html = "".join(f'<button type="button" class="chip" data-f="{f}" aria-pressed="{"true" if f == cfg["f"] else "false"}">{n}</button>' for f, n in chips)
    cards = "".join(card(c, i) for i, c in enumerate(lst)) or '<div class="empty">No hay cupones de este tipo ahora. Volvé en un rato: revisamos cada hora.</div>'
    ven = "".join(card(c, i) for i, c in enumerate(VEN))
    extra = ""
    if path == "":
        extra = f'''
<section class="band w" id="relampago-sec"><h2>Ofertas relámpago y del día</h2><p class="lead">Productos con descuento por tiempo limitado, elegidos a mano. Los precios son los de Mercado Libre al momento de cargarlos.</p>
<div class="prods" id="relampago"><article class="prod"><strong>Mirá las ofertas que elegí hoy</strong><small>Mis recomendados y ofertas del día, en mi perfil de Mercado Libre.</small><a class="btn ml" href="{PERFIL}" target="_blank" rel="sponsored noopener">Ver en Mercado Libre</a></article></div></section>
<section class="band w"><h2>Recomendados de la Señora</h2><p class="lead">Productos que vale la pena mirar, con buen precio y buenas opiniones.</p>
<div class="prods" id="recomendados"><article class="prod"><strong>Mis recomendados</strong><small>Los productos que recomiendo, todos en un mismo lugar.</small><a class="btn ml" href="{PERFIL}" target="_blank" rel="sponsored noopener">Ver recomendados</a></article></div></section>'''
    social = f'''
<section class="band w" id="comunidad"><h2>Que no se te pase ningún cupón</h2><p class="lead">Avisamos los cupones nuevos apenas salen, y las promos del día con bancos, billeteras y súper.</p>
<div class="social"><div class="soc wa"><h3>Comunidad de WhatsApp</h3><p>Te llegan los cupones al celu, sin buscar nada.</p><a class="btn" href="{WA}" target="_blank" rel="noopener">{ICON["wa"]}Unirme gratis</a></div>
<div class="soc ig"><h3>@senoradecupones</h3><p>Todas las promos del día en un solo carrusel, cada mañana.</p><a class="btn" href="{IG}" target="_blank" rel="noopener">{ICON["ig"]}Seguir en Instagram</a></div></div></section>'''
    seo = ""
    if path == "":
        seo = f'''
<section class="band w txt"><h2>Cómo usar un cupón de Mercado Libre en 3 pasos</h2>
<ol class="steps"><li><strong>Copiá el código</strong><br>Tocá “Copiar” en el cupón que te sirve. Si escribís cuánto vas a gastar, la calculadora te dice cuál te conviene.</li>
<li><strong>Armá tu compra</strong><br>Revisá que llegues a la compra mínima y que el producto entre en la categoría del cupón.</li>
<li><strong>Pegalo al pagar</strong><br>En el paso de pago de Mercado Libre buscá la opción para ingresar un cupón y pegá el código.</li></ol>
<p>¿Querés más detalle? Leé la <a href="como-usar-cupones-mercado-libre/">guía completa para usar cupones de Mercado Libre</a>.</p></section>
<section class="band w faq"><h2>Preguntas frecuentes sobre cupones de Mercado Libre</h2>{faq_html()}</section>'''
    body = f'''<body>
{nav(path, b)}
{crumbs(b, cfg["h1"]) if path else ""}
<main data-base="{b}" data-filtro="{cfg["f"]}">
<section class="w head"><h1>{e(cfg["h1"])}</h1><p>{e(cfg["intro"])}</p>
<div class="meta"><span class="pill"><i></i><span id="upd">Actualizado {ACT.strftime("%d/%m, %H:%M")} hs</span></span><span class="pill">{len(VIG)} cupones vigentes</span>{social_btns()}</div></section>
<section class="w" aria-label="Cupones"><div class="tools">
<div class="chips" role="group" aria-label="Filtrar cupones">{chips_html}</div>
<div class="field"><label for="monto">¿Cuánto vas a gastar?</label><input id="monto" type="number" inputmode="numeric" min="0" step="1000" placeholder="Ej: 600000"></div>
<div class="field"><label for="orden">Ordenar</label><select id="orden"><option value="destacados">Verificados primero</option><option value="ahorro">Mayor ahorro</option><option value="minimo">Menor compra mínima</option><option value="vence">Vencen antes</option></select></div>
<div class="field" style="grid-column:1/-1"><label for="buscar">Buscar</label><input id="buscar" type="search" placeholder="Código o categoría, ej: Nintendo"></div>
<div class="calc" id="calc" aria-live="polite">Escribí cuánto vas a gastar y te mostramos qué cupón te conviene.</div></div>
<div class="grid" id="cupones">{cards}</div>
<details class="vencidos" id="vencidos"{" hidden" if not VEN else ""}><summary>Cupones vencidos (<span id="nv">{len(VEN)}</span>)</summary><div class="grid" id="vencidos-grid">{ven}</div></details>
</section>{extra}{social}{seo}
</main>
{pie(b)}'''
    return head(path, cfg["t"], cfg["d"], ld) + body

def pagina_guia():
    path = "como-usar-cupones-mercado-libre/"; b = "../"
    t = f"Cómo usar cupones de Mercado Libre: guía paso a paso | {NOMBRE}"
    d = "Guía para usar cupones de descuento en Mercado Libre Argentina: dónde se cargan, compra mínima, tope, categorías y por qué a veces no funcionan."
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "HowTo", "name": "Cómo usar un cupón de Mercado Libre", "step": [
            {"@type": "HowToStep", "name": "Copiá el código", "text": "Elegí un cupón vigente y copiá su código."},
            {"@type": "HowToStep", "name": "Armá tu compra", "text": "Agregá productos hasta pasar la compra mínima del cupón, dentro de sus categorías."},
            {"@type": "HowToStep", "name": "Ingresá el cupón al pagar", "text": "En el paso de pago, buscá la opción para ingresar un cupón y pegá el código."}]},
        faq_ld(), bread_ld(path, "Cómo usar cupones")]}
    body = f'''<body>
{nav(path, b)}{crumbs(b, "Cómo usar cupones")}
<main data-base="{b}" class="w"><section class="head"><h1>Cómo usar cupones de Mercado Libre</h1><p>Todo lo que necesitás saber para que el descuento te salga bien a la primera.</p>
<div class="meta"><a class="btn ml" href="../">Ver los cupones de hoy</a>{social_btns()}</div></section>
<section class="band txt"><h2>Los tres datos que tenés que mirar</h2>
<p><strong>Compra mínima.</strong> Es lo mínimo que tiene que sumar tu carrito para que el cupón funcione. Un cupón de $50.000 OFF con mínimo de $500.000 no se aplica si tu compra es de $480.000.</p>
<p><strong>Tope.</strong> En los cupones de porcentaje, es lo máximo que te descuentan. Un 20% con tope de $25.000 te ahorra $25.000 como máximo, aunque compres por más.</p>
<p><strong>Categorías.</strong> Algunos cupones valen para todo Mercado Libre y otros solo para ciertos productos, como Nintendo o accesorios para autos.</p></section>
<section class="band txt"><h2>Paso a paso</h2><ol class="steps"><li><strong>Copiá el código</strong><br>Desde la lista de cupones de hoy, tocá “Copiar”.</li><li><strong>Armá tu carrito</strong><br>Sumá lo que vas a comprar y revisá que pase la compra mínima.</li><li><strong>Ingresá el cupón al pagar</strong><br>En el paso de pago buscá la opción para agregar un cupón y pegá el código.</li></ol></section>
<section class="band txt"><h2>Cupón de monto fijo o de porcentaje: ¿cuál conviene?</h2>
<p>Si tu compra es grande y pasa el mínimo, los de monto fijo suelen dejar más ahorro. Si tu compra es más chica, un porcentaje sin compra mínima alta puede ser mejor. La calculadora de la <a href="../">página de cupones</a> hace la cuenta por vos.</p></section>
<section class="band faq"><h2>Preguntas frecuentes</h2>{faq_html()}</section>
<section class="band"><h2>Recibí los cupones nuevos</h2><div class="meta">{social_btns()}</div></section>
</main>
{pie(b)}'''
    return head(path, t, d, ld) + body

# ---------- Tienda (productos de afiliada por categoría) ----------
PRECIO_DIAS = 3   # un precio visto hace más días que esto no se muestra: se invita a ver el precio en ML
def pagina_tienda():
    path = "tienda/"; b = "../"
    try: pr = json.loads((RAIZ / "productos.json").read_text(encoding="utf-8"))
    except Exception: pr = {}
    cats = pr.get("categorias", []); prods = pr.get("recomendados", []); listas = pr.get("listas", [])
    def fresco(x):
        v = x.get("visto")
        if not v: return False
        try: return (AHORA.date() - dt.date.fromisoformat(v)).days <= PRECIO_DIAS
        except Exception: return False
    def tarjeta(x):
        img = f'<img src="{e(x["imagen"])}" alt="{e(x["nombre"])}" loading="lazy" width="300" height="300">' if x.get("imagen") else ""
        if x.get("precio") and fresco(x):
            precio = f'<div><b>{pesos(x["precio"])}</b> ' + (f'<s>{pesos(x["precio_antes"])}</s>' if x.get("precio_antes") else "") + '</div>'
            off = f'<span class="off">{e(x["descuento"])}</span>' if x.get("descuento") else ""
            nota = f'<small>Precio visto el {dt.date.fromisoformat(x["visto"]).strftime("%d/%m")}</small>'
        else:
            precio = off = ""; nota = '<small>Mirá el precio de hoy en Mercado Libre</small>'
        link = e(x.get("link") or PERFIL)
        return f'<article class="prod">{img}<strong>{e(x["nombre"])}</strong>{precio}{off}{nota}<a class="btn ml" href="{link}" target="_blank" rel="sponsored noopener">Ver en Mercado Libre</a></article>'
    secciones = ""; saltos = ""; items_ld = []
    for c in cats:
        lst = [x for x in prods if x.get("categoria") == c["id"]]
        if not lst: continue
        cid = e(c["id"]); cn = e(c["nombre"]); cb = e(c.get("bajada", ""))
        saltos += f'<a class="chip" href="#{cid}">{cn}</a>'
        tarjetas = "".join(tarjeta(x) for x in lst)
        secciones += f'<section class="band w" id="{cid}"><h2>{cn}</h2><p class="lead">{cb}</p><div class="gondola">{tarjetas}</div></section>'
        items_ld += lst
    if listas:
        saltos += '<a class="chip" href="#listas">Mis listas</a>'
        ls = "".join(f'<a class="lista" href="{e(l["link"])}" target="_blank" rel="sponsored noopener"><strong>{e(l["nombre"])}</strong><small>{e(l.get("bajada", ""))}</small><span>Ver la lista</span></a>' for l in listas)
        secciones += f'<section class="band w" id="listas"><h2>Mis listas en Mercado Libre</h2><p class="lead">Si no encontrás lo que buscás acá, en mis listas hay muchísimo más.</p><div class="listas">{ls}</div></section>'
    if not secciones:
        secciones = f'<section class="band w"><div class="prods"><article class="prod solo"><strong>Mis recomendados</strong><small>Todos los productos que recomiendo, en un mismo lugar.</small><a class="btn" href="{PERFIL}" target="_blank" rel="sponsored noopener">Ver recomendados</a></article></div></section>'
    t = "Tienda de La Señora de los Cupones: productos recomendados en Mercado Libre"
    d = "Celulares, auriculares, notebooks, juegos y electro que recomienda La Señora de los Cupones, con link directo a Mercado Libre. Combinalos con los cupones del día."
    ld = {"@context": "https://schema.org", "@graph": [bread_ld(path, "Tienda"), {"@type": "ItemList", "name": "Productos recomendados", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": x["nombre"], "url": x.get("link") or PERFIL} for i, x in enumerate(items_ld)]}]}
    body = f"""<body>
{nav(path, b)}
{crumbs(b, "Tienda")}
<main data-base="{b}">
<section class="w head"><div><h1>La tienda de la Señora</h1><p>Productos que elegí por buen precio y buenas opiniones. Comprás en Mercado Libre, con su envío y su garantía. Antes de pagar, fijate si algún <a href="{b}">cupón de hoy</a> te sirve.</p></div></section>
<nav class="w saltos" aria-label="Categorías">{saltos}</nav>
{secciones}
<p class="w aviso">Los links de esta página son de afiliada: si comprás por ahí, puedo ganar una comisión sin costo extra para vos. Precios y stock los define Mercado Libre y pueden cambiar.</p>
</main>
<section class="w band"><h2>Seguí a la Señora</h2><p class="lead">Cupones nuevos al celu por WhatsApp y las promos del día en Instagram.</p><div class="btns">{social_btns()}</div></section>
{pie(b)}"""
    return head(path, t, d, ld) + body


def main():
    for path, cfg in PAGINAS.items():
        out = RAIZ / path / "index.html"; out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(pagina_cupones(path, cfg), encoding="utf-8")
    g = RAIZ / "como-usar-cupones-mercado-libre" / "index.html"; g.parent.mkdir(exist_ok=True)
    g.write_text(pagina_guia(), encoding="utf-8")
    tnd = RAIZ / "tienda" / "index.html"; tnd.parent.mkdir(exist_ok=True)
    tnd.write_text(pagina_tienda(), encoding="utf-8")
    hoy = ACT.date().isoformat()
    urls = list(PAGINAS) + ["como-usar-cupones-mercado-libre/", "tienda/"]
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{hoy}</lastmod><changefreq>hourly</changefreq></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (RAIZ / ".nojekyll").write_text("", encoding="utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    (RAIZ / "404.html").write_text(head("", f"Página no encontrada | {NOMBRE}", "Esta página no existe.", {"@context": "https://schema.org", "@type": "WebPage"}).replace('content="index,follow,max-image-preview:large"', 'content="noindex"').replace('href="assets/', f'href="{BASE}assets/') +
        f'<body>{nav("x", BASE)}<main data-base="{BASE}" class="w"><section class="head"><h1>Esta página no existe</h1><p>Pero los cupones sí.</p><div class="meta"><a class="btn ml" href="{BASE}">Ver los cupones de hoy</a></div></section></main><footer><div class="w"><p>La Señora de los Cupones</p></div></footer></body></html>', encoding="utf-8")
    print(f"Listo: {len(VIG)} vigentes, {len(VEN)} vencidos, {len(urls)} páginas.")

if __name__ == "__main__":
    main()
