# La Señora de los Cupones · sitio web

Lo que se sube a internet es la carpeta `sitio/` (HTML + CSS + JS, sin frameworks).

## Estructura
- `sitio/cupones.json` — LOS CUPONES. Es lo único que cambia cada hora.
- `sitio/productos.json` — ofertas relámpago y recomendados (arranca vacío; si está vacío se ve una tarjeta al perfil de afiliada).
- `sitio/index.html` y las carpetas `cupones-monto-fijo/`, `cupones-porcentaje/`, `cupones-por-categoria/`, `como-usar-cupones-mercado-libre/` — páginas generadas por `build.py`. No editarlas a mano.
- `sitio/assets/` — estilo.css, app.js, favicon.svg, og.png.
- `sitio/sitemap.xml`, `sitio/robots.txt`, `sitio/404.html` — generados por `build.py`.
- `build.py` — arma todo desde cupones.json. Arriba tiene `SITE_URL` (hoy `https://vickol.com.ar/senoradecupones`, servido por GitHub Pages desde el repo VickolC/senoradecupones, que hereda el dominio vickol.com.ar de su sitio principal).

## Formato de cada cupón (en `cupones`)
{"codigo": "RENOS80K", "titulo": "$80.000 OFF", "tipo": "monto" | "porcentaje",
 "valor": 80000 (pesos) o 20 (porcentaje), "minimo": 800000 | null, "tope": 25000 | null,
 "aplica": "Todo Mercado Libre" | "Productos Nintendo" | ...,
 "vence": "2026-12-25T23:59:00-03:00" | null,
 "estado": "verificado" | "sin_verificar" | "vencido",
 "fuente": "texto corto", "encontrado": "2026-12-20T10:40:00-03:00", "link": null | link de afiliada, "nota": ""}
Arriba de todo: "actualizado": hora de la pasada (ISO con -03:00).

Verificado = visto en la fuente oficial de ML, o en dos fuentes distintas con vigencia del día (o lo pasó Vickol + una fuente).
Un cupón con "vence" ya pasado se muestra solo como vencido, aunque diga otra cosa. Los que dejan de figurar en las fuentes o Vickol prueba y no andan: "estado": "vencido" con una nota. Borrar de la lista los vencidos de más de 7 días.

## Pasada de cada hora
1. Leer `sitio/cupones.json`, sumar los nuevos, actualizar estados, poner "actualizado".
2. `python3 build.py` (reescribe páginas, sitemap con fecha nueva).
3. Publicar (ver abajo). La web además relee cupones.json cada vez que alguien la abre y cada 15 minutos.

## Ponerla online (gratis)
Opción recomendada: repositorio en GitHub + Cloudflare Pages (o Netlify), carpeta a publicar `sitio/`, sin comando de build.
Cada vez que la rutina sube un cupones.json nuevo al repo, se publica sola en 1 o 2 minutos.
Dominio: subdominio `cupones.vickol.com.ar` con un registro CNAME en el DNS de vickol.com.ar, o un dominio propio aparte.
Después: alta en Google Search Console, verificar el dominio y enviar `sitemap.xml`.

## Ofertas relámpago y del día (`productos.json`)
{"actualizado": "...", "relampago": [ {"nombre": "...", "precio": 57899, "precio_antes": 188000, "descuento": "69% OFF",
  "link": "https://meli.la/... (link de afiliada de Vickol)", "imagen": "https://http2.mlstatic.com/...webp",
  "vence": "2026-12-20T23:59:00-03:00", "nota": "Oferta del día en Mercado Libre"} ], "recomendados": [ mismo formato, sin "vence" ]}
- Los productos con "vence" pasado se ocultan solos; si no queda ninguno se ve la tarjeta al perfil de afiliada.
- Links de afiliada: Mercado Libre > Afiliados > Generador de productos recomendados (acepta varias URLs de producto a la vez; no acepta listados).
- Las ofertas relámpago de ML duran pocas horas (cambian de a tandas); las "Oferta del día" duran el día. Para una lista fija conviene usar ofertas del día y renovarlas cada mañana.
- Cambiar productos.json no requiere correr build.py (la web lo lee al abrir), pero no molesta.

## Tienda (30/12)
Página `tienda/` generada por build.py desde `productos.json`:
- `categorias`: [{"id","nombre","bajada"}], en el orden en que se muestran.
- `recomendados`: cada producto lleva además `"categoria"` (un id de arriba) y `"visto"` (AAAA-MM-DD, día en que se miró el precio).
  Si el precio tiene más de 3 días (`PRECIO_DIAS` en build.py), no se muestra: la tarjeta dice "Mirá el precio de hoy en Mercado Libre".
- `listas`: listas de afiliada de Vickol [{"nombre","bajada","link"}].
Pasada diaria de la tienda: revisar cada producto en ML (precio, descuento, stock), actualizar `precio`, `precio_antes`, `descuento`, `visto`;
sacar los que no tienen stock; correr `python3 build.py` y publicar. Productos nuevos necesitan link de afiliada:
ML > Afiliados > Generador de productos recomendados (con la sesión de Vickol).
