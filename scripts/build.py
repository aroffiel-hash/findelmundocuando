#!/usr/bin/env python3
"""Genera site/data.json desde Polymarket. Solo biblioteca estándar de Python."""
import gzip
import hashlib
import html
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SITIO = RAIZ / 'site'
DATOS = RAIZ / 'data'
GAMMA = 'https://gamma-api.polymarket.com'
UA = 'Mozilla/5.0'
AVISOS = []


# ---------- utilidades ----------
def bajar(url, cuerpo=None, cabeceras=None, espera=30):
    # Polymarket exige gzip en páginas de más de 50 eventos (si no, responde 406).
    h = {'User-Agent': UA, 'Accept': '*/*', 'Accept-Encoding': 'gzip'}
    h.update(cabeceras or {})
    req = urllib.request.Request(url, data=cuerpo, headers=h)
    with urllib.request.urlopen(req, timeout=espera) as r:
        crudo = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            crudo = gzip.decompress(crudo)
        return crudo


def pedir(url, cuerpo=None, cabeceras=None, espera=30):
    h = {'Accept': 'application/json'}
    h.update(cabeceras or {})
    crudo = bajar(url, cuerpo, h, espera)
    try:
        return json.loads(crudo.decode('utf-8'))
    except ValueError:
        raise ValueError('la respuesta no es JSON: %r' % crudo[:120])


def intenta(url):
    if not url.startswith('http'):
        return None
    try:
        return pedir(url)
    except Exception:
        return None


def carga(ruta):
    try:
        return json.loads(Path(ruta).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def escribe(ruta, obj):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(obj, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def num(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def lista(x):
    if isinstance(x, list):
        return x
    if isinstance(x, str):
        try:
            v = json.loads(x)
            return v if isinstance(v, list) else []
        except ValueError:
            return []
    return []


def reciente(iso, dias=7):
    try:
        d = datetime.fromisoformat(str(iso).replace('Z', '+00:00'))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return datetime.now(timezone.utc) - d < timedelta(days=dias)
    except (ValueError, TypeError):
        return False


# ---------- números ----------
def precio(m):
    """Regla de Polymarket: punto medio; si el diferencial pasa de 0.10, última operación."""
    bid, ask = m.get('bestBid'), m.get('bestAsk')
    if bid is not None and ask is not None:
        b, a = num(bid, -1), num(ask, -1)
        if 0 <= b <= a <= 1 and a > 0 and (a - b) <= 0.10:
            return (a + b) / 2
    ltp = num(m.get('lastTradePrice'), -1)
    if 0 < ltp < 1:
        return ltp
    op = lista(m.get('outcomePrices'))
    if op and 0 < num(op[0], -1) < 1:
        return num(op[0])
    return None


def momio(p):
    if p is None or p <= 0 or p >= 1:
        return ''
    if p > 0.5:
        return '-' + str(int(round(100 * p / (1 - p))))
    return '+' + str(int(round(100 * (1 - p) / p)))


# ---------- listas ----------
_PAT = {}
_FRASES = None
BORDE_A, BORDE_B = r'(?<![a-z0-9])', r'(?![a-z0-9])'


def tiene(texto, claves):
    k = tuple(claves)
    if k not in _PAT:
        alt = '|'.join(re.escape(c) for c in sorted(k, key=len, reverse=True))
        _PAT[k] = re.compile(BORDE_A + '(?:' + alt + ')' + BORDE_B)
    return bool(_PAT[k].search(texto))


def _frases():
    global _FRASES
    if _FRASES is None:
        fr = [(c, n) for n, p in C.PAISES.items() for c in p['claves']]
        fr += [(c, None) for c in C.IGNORAR]
        fr.sort(key=lambda t: -len(t[0]))
        _FRASES = [(re.compile(BORDE_A + re.escape(c) + BORDE_B), n) for c, n in fr]
    return _FRASES


def paises_de(texto):
    """Países mencionados, en orden de aparición. Las frases largas tapan a las cortas."""
    t = texto.lower()
    hallados = {}
    for rx, n in _frases():
        hits = list(rx.finditer(t))
        if not hits:
            continue
        if n is not None and n not in hallados:
            hallados[n] = hits[0].start()
        t = rx.sub(lambda m: ' ' * (m.end() - m.start()), t)
    return [n for n, _ in sorted(hallados.items(), key=lambda kv: kv[1])]


def tipo_de(texto):
    """'catastrofe', 'poder' o 'ruido', según las listas de config."""
    t = texto.lower()
    for frase in C.IGNORAR_TIPO:
        t = t.replace(frase, ' ')
    if tiene(t, C.CLAVES_CATASTROFE):
        return 'catastrofe'
    if tiene(t, C.CLAVES_RUIDO):
        return 'ruido'
    if tiene(t, C.CLAVES_PODER):
        return 'poder'
    return 'ruido'


MESES = dict(january='enero', february='febrero', march='marzo', april='abril', may='mayo',
             june='junio', july='julio', august='agosto', september='septiembre',
             october='octubre', november='noviembre', december='diciembre')
_RX_DIA = re.compile(r'^(?:by |before |on )?(' + '|'.join(MESES) + r') (\d{1,2})(?:st|nd|rd|th)?(?:,? (\d{4}))?$', re.I)
_RX_MES = re.compile(r'^(?:by |before |in )?(' + '|'.join(MESES) + r') (\d{4})$', re.I)


def fecha_es(etiqueta):
    """'January 31, 2027' -> '31 de enero de 2027'. Si no es una fecha, cadena vacía."""
    t = (etiqueta or '').strip()
    m = _RX_DIA.match(t)
    if m:
        return '%d de %s' % (int(m.group(2)), MESES[m.group(1).lower()]) + (' de ' + m.group(3) if m.group(3) else '')
    m = _RX_MES.match(t)
    if m:
        return '%s de %s' % (MESES[m.group(1).lower()], m.group(2))
    return ''


def con_plazo(titulo, fecha):
    # 'Houthis enter Aden by...?' + '31 de diciembre' -> 'antes del 31 de diciembre'.
    # '...ceasefire continues through...?' -> 'hasta el 31 de diciembre'.
    if not fecha:
        return fecha
    t = titulo.lower()
    dia = fecha[0].isdigit()
    if re.search(r'\bthrough\b', t):
        return ('hasta el ' if dia else 'hasta ') + fecha
    if re.search(r'\b(by|before)\b', t):
        return ('antes del ' if dia else 'antes de ') + fecha
    return fecha


def sector_de(texto, paises):
    t = texto.lower()
    for sid, claves in C.TEMAS_ALTOS:
        if tiene(t, claves):
            return sid
    fuera = [n for n in paises if n != '840']
    if fuera:
        return C.PAISES[fuera[0]]['sector']
    for sid, claves in C.TEMAS:
        if tiene(t, claves):
            return sid
    return 'eeuu' if '840' in paises else 'otros'


# ---------- Polymarket ----------
def eventos_de(slug):
    base = {'tag_slug': slug, 'closed': 'false', 'limit': '100'}
    orden = {'order': 'volume24hr', 'ascending': 'false'}
    intentos = [('keyset', dict(base, **orden)), ('keyset', base),
                ('clasico', dict(base, **orden)), ('clasico', base)]
    ultimo = ''
    for modo, q in intentos:
        try:
            salida, cursor = [], None
            for pagina in range(C.MAX_PAGINAS):
                p = dict(q)
                if modo == 'keyset':
                    if cursor:
                        p['after_cursor'] = cursor
                    d = pedir(GAMMA + '/events/keyset?' + urllib.parse.urlencode(p))
                    lote = d.get('events') or []
                    cursor = d.get('next_cursor')
                    salida += lote
                    if not cursor or not lote:
                        break
                else:
                    p['offset'] = str(pagina * 100)
                    d = pedir(GAMMA + '/events?' + urllib.parse.urlencode(p))
                    lote = d if isinstance(d, list) else (d.get('events') or d.get('data') or [])
                    salida += lote
                    if len(lote) < 100:
                        break
            print('  %-14s %4d eventos (%s)' % (slug, len(salida), modo))
            return salida
        except Exception as err:
            ultimo += '%s: %s | ' % (modo, err)
    AVISOS.append('Etiqueta %s sin respuesta: %s' % (slug, ultimo))
    return []


def linea_de(m, minimo):
    if not isinstance(m, dict) or m.get('closed') or m.get('archived') or m.get('active') is False:
        return None
    if [str(o).lower() for o in lista(m.get('outcomes'))] != ['yes', 'no']:
        return None
    vol = num(m.get('volumeNum'), num(m.get('volume')))
    if vol < minimo:
        return None
    p = precio(m)
    if p is None:
        return None
    etiqueta = (m.get('groupItemTitle') or '').strip()
    return dict(
        id=str(m.get('id')), pregunta=(m.get('question') or '').strip(),
        etiqueta=etiqueta, etiqueta_es=fecha_es(etiqueta),
        p=round(p, 4), momio=momio(p),
        d1=round(num(m.get('oneDayPriceChange')) * 100, 1),
        d7=round(num(m.get('oneWeekPriceChange')) * 100, 1),
        vol=round(vol), vol24=round(num(m.get('volume24hr'))),
        cierre=m.get('endDate') or '',
        delgado=bool(num(m.get('spread')) > 0.10 or num(m.get('liquidityNum'), 1e9) < 1000),
    )


def evento_de(e):
    slug = e.get('slug') or ''
    if not slug or slug in C.VETADOS:
        return None
    if e.get('closed') or e.get('archived') or e.get('active') is False:
        return None
    etiquetas = {(t.get('slug') or '').lower() for t in (e.get('tags') or []) if isinstance(t, dict)}
    if etiquetas & C.ETIQUETAS_VETADAS:
        return None
    fijado = slug in C.FIJADOS
    minimo = 0 if fijado else C.MIN_VOLUMEN
    lineas = [l for l in (linea_de(m, minimo) for m in (e.get('markets') or [])) if l]
    if not lineas:
        return None
    lineas.sort(key=lambda l: -l['vol'])
    mas = max(0, len(lineas) - C.MAX_LINEAS_POR_EVENTO)
    lineas = lineas[:C.MAX_LINEAS_POR_EVENTO]
    lineas.sort(key=lambda l: (l['cierre'] or '9999', -l['p']))
    titulo = (e.get('title') or lineas[0]['pregunta']).strip()
    for l in lineas:
        l['etiqueta_es'] = con_plazo(titulo, l['etiqueta_es'])
    texto = titulo + ' ' + ' '.join(l['pregunta'] for l in lineas)
    paises = paises_de(texto)
    sector = C.REUBICADOS.get(slug) or sector_de(texto, paises)
    tipo = tipo_de(texto)
    if fijado and tipo == 'ruido':
        tipo = 'catastrofe'
    sub = next((C.PAISES[n]['sub'] for n in paises if C.PAISES[n]['sub']), '')
    letra = (e.get('description') or '').strip()
    if not letra:
        letra = next(((m.get('description') or '').strip() for m in (e.get('markets') or [])
                      if isinstance(m, dict) and m.get('description')), '')
    return dict(
        id=str(e.get('id')), slug=slug, titulo_en=titulo, titulo='', sector=sector, tipo=tipo,
        paises=paises, subregion=sub,
        vol=round(num(e.get('volume')) or sum(l['vol'] for l in lineas)),
        vol24=round(num(e.get('volume24hr')) or sum(l['vol24'] for l in lineas)),
        cierre=e.get('endDate') or '', nuevo=reciente(e.get('creationDate') or e.get('createdAt')),
        polaridad='', cuenta_si='', importa='', letra=letra[:900], fijado=fijado,
        lineas=lineas, mas=mas,
    )


# ---------- datos de apoyo ----------
def poblacion():
    ruta = DATOS / 'poblacion.json'
    guardado = carga(ruta)
    if guardado.get('pob') and reciente(guardado.get('fecha'), 30):
        return guardado['pob']
    try:
        d = pedir('https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL'
                  '?format=json&mrnev=1&per_page=400')
        pob = {f['countryiso3code']: int(f['value']) for f in d[1]
               if f.get('value') and f.get('countryiso3code')}
        if len(pob) > 100:
            escribe(ruta, dict(fecha=datetime.now(timezone.utc).isoformat(), pob=pob))
            return pob
    except Exception as err:
        AVISOS.append('Población sin actualizar: %s' % err)
    return guardado.get('pob') or {}


def mientras_tanto():
    casos = [dict(c) for c in C.MIENTRAS_TANTO]
    for c in casos:
        if c.get('auto') != 'techforpalestine':
            continue
        try:
            d = pedir('https://data.techforpalestine.org/api/v3/summary.json')
            g = d.get('gaza') if isinstance(d.get('gaza'), dict) else d
            k = g.get('killed')
            total = k.get('total') if isinstance(k, dict) else k
            if isinstance(total, (int, float)) and total >= c['cifra']:
                c['cifra'] = int(total)
                c['fecha'] = str(g.get('last_update') or g.get('lastDailyUpdate') or c['fecha'])[:10]
        except Exception as err:
            AVISOS.append('Cifra de Gaza sin actualizar: %s' % err)
    return casos


# ---------- titulares ----------
_CLAVES_TIT = None


def paises_titular(texto):
    """Países del tablero que menciona un titular, en inglés o en español."""
    global _CLAVES_TIT
    if _CLAVES_TIT is None:
        _CLAVES_TIT = {n: p['claves'] + [p['es'].lower()] +
                       [k for k in C.CLAVES_ES.get(n, '').split('|') if k]
                       for n, p in C.PAISES.items()}
    t = texto.lower()
    for frase in C.IGNORAR + C.IGNORAR_ES:
        t = t.replace(frase, ' ')
    return [n for n, claves in _CLAVES_TIT.items() if tiene(t, claves)]


def relevante(titulo):
    """Países del titular si toca al tablero; None si no entra."""
    t = titulo.lower()
    if tiene(t, C.TITULARES_VETO):
        return None
    paises = paises_titular(titulo)
    if [n for n in paises if n != '840'] or tiene(t, C.TITULARES_TEMAS):
        return paises
    return None


def _local(etiqueta):
    return etiqueta.rsplit('}', 1)[-1].lower() if isinstance(etiqueta, str) else ''


def _fecha(texto):
    t = (texto or '').strip()
    if not t:
        return None
    try:
        d = parsedate_to_datetime(t)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(t.replace('Z', '+00:00'))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def leer_rss(crudo):
    """Lista de (título, enlace, fecha) de un RSS o Atom."""
    if len(crudo) > 5000000 or b'<!ENTITY' in crudo:
        raise ValueError('RSS no aceptado')
    salida = []
    for it in ET.fromstring(crudo).iter():
        if _local(it.tag) not in ('item', 'entry'):
            continue
        titulo, enlace, fecha = '', '', None
        for h in it:
            nombre = _local(h.tag)
            if nombre == 'title' and not titulo:
                titulo = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', ''.join(h.itertext()))).split())
            elif nombre == 'link' and not enlace:
                cand = (h.text or h.get('href') or '').strip()
                if cand.startswith(('http://', 'https://')):
                    enlace = cand
            elif nombre in ('pubdate', 'published', 'updated', 'date') and fecha is None:
                fecha = _fecha(h.text)
        if titulo and enlace:
            salida.append((titulo, enlace, fecha))
    return salida


_RX_FOTO = [
    re.compile(r'''<meta[^>]+(?:property|name)=["']og:image(?::secure_url)?["'][^>]*?content=["']([^"']+)''', re.I),
    re.compile(r'''<meta[^>]+content=["']([^"']+)["'][^>]*?(?:property|name)=["']og:image["']''', re.I),
    re.compile(r'''<meta[^>]+(?:property|name)=["']twitter:image(?::src)?["'][^>]*?content=["']([^"']+)''', re.I),
]


def foto_en(pagina):
    # La imagen que una nota declara para compartirse (og:image), solo si va por https.
    for rx in _RX_FOTO:
        m = rx.search(pagina)
        if not m:
            continue
        u = html.unescape(m.group(1)).strip()
        if u.startswith('//'):
            u = 'https:' + u
        if u.startswith('http://'):
            u = 'https://' + u[7:]
        if u.startswith('https://') and not re.search(r'[\s"<>]', u):
            return u
    return ''


def pon_fotos(noticias):
    # Agrega 'foto' a cada titular. La imagen no se copia: el sitio la muestra desde el medio.
    limite = time.time() + C.FOTOS_SEGUNDOS
    for n in noticias:
        n['foto'] = ''
        if time.time() > limite:
            continue
        try:
            n['foto'] = foto_en(bajar(n['u'], espera=10)[:600000].decode('utf-8', 'replace'))
        except Exception:
            pass
    # Una misma imagen en varias notas del mismo medio es su logotipo, no una foto.
    veces = {}
    for n in noticias:
        if n['foto']:
            veces[(n['f'], n['foto'])] = veces.get((n['f'], n['foto']), 0) + 1
    for n in noticias:
        if veces.get((n['f'], n['foto']), 0) > 1:
            n['foto'] = ''
    print('  fotos: %d de %d titulares' % (sum(bool(n['foto']) for n in noticias), len(noticias)))


def titulares(con_mercado):
    """Titulares recientes que tocan al tablero, alternando fuentes."""
    ahora = datetime.now(timezone.utc)
    limite = ahora - timedelta(hours=C.TITULARES_HORAS)
    por_fuente, vistos = [], set()
    for fuente, url in C.FUENTES_TITULARES:
        try:
            filas = leer_rss(bajar(url, espera=20))
        except Exception as err:
            AVISOS.append('Titulares de %s sin respuesta: %s' % (fuente, err))
            continue
        buenos = []
        for titulo, enlace, fecha in filas:
            if fecha and not (limite <= fecha <= ahora + timedelta(hours=1)):
                continue
            paises = relevante(titulo)
            huella = re.sub(r'\W+', ' ', titulo.lower()).strip()
            if paises is None or huella in vistos:
                continue
            vistos.add(huella)
            buenos.append((any(n in con_mercado for n in paises), fecha or limite,
                           dict(t=titulo[:220], u=enlace, f=fuente, paises=paises,
                                fecha=fecha.strftime('%Y-%m-%dT%H:%M:%SZ') if fecha else '')))
        buenos.sort(key=lambda x: (x[0], x[1]), reverse=True)
        por_fuente.append([x[2] for x in buenos[:C.TITULARES_POR_FUENTE]])
        print('  %-16s %3d titulares, %d relevantes' % (fuente, len(filas), len(buenos)))
    salida = []
    for i in range(C.TITULARES_POR_FUENTE):
        salida += [g[i] for g in por_fuente if len(g) > i]
    return salida[:C.TITULARES_MAX]


# ---------- textos ----------
SISTEMA = (
    'Eres editor de un boletín en español de México que muestra, con mirada crítica, lo que los '
    'mercados de predicción apuestan sobre catástrofes. Recibes una lista JSON de eventos de '
    'Polymarket con título, reglas de resolución y líneas. Devuelve SOLO un objeto JSON con esta '
    'forma: {"eventos":[{"id":"...","titulo":"...","lineas":{"<id de línea>":"..."},'
    '"cuenta_si":"...","importa":"...","polaridad":"escalada|distension|neutro"}]}. '
    'titulo: la pregunta en español claro, máximo 90 caracteres; si el título original no trae fecha '
    '(por ejemplo, termina en "by...?"), no pongas ninguna fecha en el título. lineas: una etiqueta corta '
    '(máximo 40 caracteres) por cada línea recibida. cuenta_si: en una o dos frases, qué tiene que '
    'pasar exactamente para que se resuelva como Sí, según las reglas. importa: una frase sobre a '
    'quién afectaría y cómo. polaridad: escalada si que ocurra implica más violencia o daño, '
    'distension si implica menos, neutro en otro caso. Reglas de lenguaje: usa "gobierno" para '
    'todos los países y nunca "régimen"; di "Asia Occidental", no "Medio Oriente"; nombra países, '
    'no continentes; sin adjetivos sensacionalistas. No inventes hechos, fechas ni números: usa '
    'solo lo que viene en el texto recibido. Escribe horas y cantidades como vienen en las reglas '
    '(por ejemplo, 11:59 PM ET).'
)


def clave_de(ev):
    huella = hashlib.md5((ev['titulo_en'] + ev['letra']).encode('utf-8')).hexdigest()[:8]
    return ev['id'] + ':' + huella


PALABRAS_NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7',
                'eight': '8', 'nine': '9', 'ten': '10', 'eleven': '11', 'twelve': '12'}
DESCARTES = {}


def recorta(t, tope):
    """Corta en el último espacio antes del tope y marca el corte con '…'."""
    if len(t) <= tope:
        return t
    return t[:tope - 1].rsplit(' ', 1)[0].rstrip(',;:') + '…'


HORA = re.compile(r'(?<![\d:])(\d{1,2}):(\d{2})(?:\s*([AaPp])\.?\s*[Mm]\b\.?)?')
CIFRA = re.compile(r'\d+(?:[.,]\d+)*')
MILES = re.compile(r'\d{1,3}(?:([.,])\d{3})(?:\1\d{3})*')


def cifra(n):
    """Una cifra tal como se compara: sin separador de miles solo si agrupa exactamente tres dígitos
    (1.000, 12,500); los decimales quedan tal cual (1.5 no es 15)."""
    n = n.strip('.,')
    return re.sub(r'[.,]', '', n) if MILES.fullmatch(n) else n


def horas_de(fuente):
    """Horas de la fuente, cada una válida como unidad: 11:59 PM acepta "11:59" y "23:59"."""
    validas = set()
    for h, m, ampm in HORA.findall(fuente):
        validas.add('%d:%s' % (int(h), m))
        if ampm:
            validas.add('%d:%s' % (int(h) % 12 + (12 if ampm.lower() == 'p' else 0), m))
    return validas


def numeros_de(fuente):
    """Cifras sueltas de la fuente (las horas no cuentan: un 23 aislado no sale de 11:59 PM),
    más los números del uno al doce escritos con palabra en inglés."""
    nums = {cifra(n) for n in CIFRA.findall(HORA.sub(' ', fuente))}
    nums |= {v for k, v in PALABRAS_NUM.items() if re.search(r'\b%s\b' % k, fuente, re.I)}
    return nums


def limpio(texto, fuente, tope=320):
    """Texto del modelo, o '' si trae una cifra u hora que no está en la fuente.
    Se compara cifra por cifra, no como subcadena: "20" no sale de "2026"."""
    t = recorta(' '.join(str(texto or '').split()), tope)
    horas, nums = horas_de(fuente), numeros_de(fuente)
    for h, m, _ in HORA.findall(t):
        if '%d:%s' % (int(h), m) not in horas:
            return _descarta('%s:%s' % (h, m))
    for n in CIFRA.findall(HORA.sub(' ', t)):
        if cifra(n) not in nums:
            return _descarta(n.strip('.,'))
    return t


def _descarta(n):
    DESCARTES[n] = DESCARTES.get(n, 0) + 1
    return ''


def proveedores():
    """Servicios que redactan los textos, en orden de preferencia (config.PROVEEDORES), si tienen llave."""
    return [(nombre, url, modelo, os.environ[var], {}) for nombre, url, modelo, var, _ in C.PROVEEDORES
            if os.environ.get(var)]


def redacta(proveedor, entrada):
    _, url, modelo, token, extra = proveedor
    # Modo JSON de Groq (console.groq.com/docs/structured-outputs, 27-12-2026: lo admiten todos los modelos y exige
    # que la instrucción pida JSON, como hace SISTEMA). Si el modelo no logra JSON válido, Groq responde 400.
    cuerpo = json.dumps(dict(model=modelo, temperature=0.2, response_format=dict(type='json_object'), messages=[
        dict(role='system', content=SISTEMA),
        dict(role='user', content=json.dumps(entrada, ensure_ascii=False))])).encode('utf-8')
    cabeceras = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
    cabeceras.update(extra)
    d = pedir(url, cuerpo, cabeceras, 120)
    USO['tokens'] = (d.get('usage') or {}).get('total_tokens')
    crudo = d['choices'][0]['message']['content']
    obj = json.loads(crudo[crudo.index('{'):crudo.rindex('}') + 1])
    if not isinstance(obj, dict) or not isinstance(obj.get('eventos'), list):
        raise ValueError('la respuesta no trae la lista "eventos"')
    return obj


def es_de_formato(err):
    """La respuesta llegó pero no sirve: JSON inválido o sin la forma pedida, o el 400 con que Groq avisa que el
    modelo no logró JSON válido. No descarta al proveedor. Un 401, 403, 429, otro error HTTP o de red, sí."""
    if isinstance(err, urllib.error.HTTPError):
        return err.code == 400
    return isinstance(err, (ValueError, KeyError, IndexError, TypeError, AttributeError))


GENERADOS = []           # ids de los eventos con texto generado en esta corrida
USO = {'tokens': None}   # tokens de la última llamada, según el proveedor


def espera_para_llamar(historial, ahora):
    """Segundos que hay que esperar antes de la siguiente llamada para que, en cualquier minuto, los tokens no pasen
    de C.TOKENS_POR_MINUTO * C.MARGEN_TOKENS. `historial`: [(segundo, tokens)] de las llamadas hechas. La siguiente
    se supone tan grande como la mayor que se ha visto (o C.TOKENS_SI_NO_SE_SABE si no hay dato)."""
    tope = C.TOKENS_POR_MINUTO * C.MARGEN_TOKENS
    previstos = max([u for _, u in historial] + [0]) or C.TOKENS_SI_NO_SE_SABE
    espera = 0
    for t, _ in sorted(historial):
        dentro = sum(u for ti, u in historial if ti > ahora + espera - 60)
        if dentro + previstos <= tope:
            break
        espera = max(espera, t + 60 - ahora)     # hasta que esa llamada salga del último minuto
    return max(0, math.ceil(espera))


def textos(eventos, cache, dormir=time.sleep, reloj=time.monotonic):
    """Pide los textos que faltan. Una 'semilla' (solo título) también cuenta como faltante."""
    vivos = proveedores()
    # Faltantes: sin texto, 'semilla', o con cuenta_si vacío que aún no se reintentó (una sola vez).
    pendientes = [e for e in eventos if cache.get(clave_de(e), {'semilla': True}).get('semilla')
                  or (not cache[clave_de(e)].get('cuenta_si') and not cache[clave_de(e)].get('reintentado'))]
    if not vivos or not pendientes:
        return
    manual = carga(DATOS / 'titulos.json')
    # Primero lo que saldría en inglés (sin título a mano ni del modelo), luego catástrofe, luego dinero.
    con_titulo = lambda e: bool((manual.get(e['titulo_en']) or {}).get('titulo') or (cache.get(clave_de(e)) or {}).get('titulo'))
    pendientes.sort(key=lambda e: (con_titulo(e), e['tipo'] != 'catastrofe', -e['vol24']))
    pendientes = pendientes[:C.LOTE * C.MAX_LLAMADAS]
    historial = []
    for i in range(0, len(pendientes), C.LOTE):
        espera = espera_para_llamar(historial, reloj())   # entre llamadas, nunca después de la última
        if espera:
            dormir(espera)
        lote = pendientes[i:i + C.LOTE]
        USO['tokens'] = None
        entrada = [dict(id=e['id'], titulo=e['titulo_en'], reglas=e['letra'][:700],
                        lineas=[dict(id=l['id'], texto=l['etiqueta'] or l['pregunta'])
                                for l in e['lineas']]) for e in lote]
        obj, malos = None, 0
        while vivos and obj is None:
            USO['tokens'] = None
            try:
                obj = redacta(vivos[0], entrada)
            except Exception as err:
                if es_de_formato(err):
                    # un reintento de este lote; si vuelve a fallar, se sigue con los demás lotes
                    malos += 1
                    historial.append((reloj(), USO['tokens'] or C.TOKENS_SI_NO_SE_SABE))
                    if malos < 2:
                        espera = espera_para_llamar(historial, reloj())
                        if espera:
                            dormir(espera)
                        continue
                    AVISOS.append('Un lote de %d textos sin generar con %s (formato inválido dos veces): %s'
                                  % (len(lote), vivos[0][0], err))
                    break
                AVISOS.append('Textos sin generar con %s: %s' % (vivos[0][0], err))
                vivos.pop(0)
        if not vivos:
            return
        if obj is None:
            continue
        historial.append((reloj(), USO['tokens'] or C.TOKENS_SI_NO_SE_SABE))
        por_id = {e['id']: e for e in lote}
        for item in obj.get('eventos') or []:
            ev = por_id.get(str(item.get('id')))
            if not ev:
                continue
            fuente = ev['titulo_en'] + ' ' + ev['letra'] + ' ' + ' '.join(
                l['pregunta'] + ' ' + l['etiqueta'] for l in ev['lineas'])
            pol = item.get('polaridad')
            lin = item.get('lineas') if isinstance(item.get('lineas'), dict) else {}
            previo = cache.get(clave_de(ev)) or {}
            GENERADOS.append(ev['id'])
            cache[clave_de(ev)] = dict(
                proveedor=vivos[0][0], modelo=vivos[0][2], reintentado=bool(previo),
                titulo=limpio(item.get('titulo'), fuente, 110) or previo.get('titulo', ''),
                cuenta_si=limpio(item.get('cuenta_si'), fuente),
                importa=limpio(item.get('importa'), fuente),
                polaridad=pol if pol in ('escalada', 'distension', 'neutro') else 'neutro',
                lineas={str(k): limpio(v, fuente, 60) for k, v in lin.items()},
            )


def sin_fecha_inventada(titulo, titulo_en):
    """El modelo a veces mete en el título una fecha que la pregunta original no trae (y se equivoca). Se la quita."""
    if not titulo or re.search(r'\d', titulo_en):
        return titulo or ''
    return re.sub(r'\s+(?:antes|hasta|para)\s+(?:de la|del|de|el|la)\s+[^?¿]*?(?=\?|$)', '', titulo).strip()


def aplica_textos(eventos, cache):
    """Pone los textos en español. data/titulos.json (escrito a mano) manda sobre el modelo."""
    manual = carga(DATOS / 'titulos.json')
    usado = {}
    for ev in eventos:
        t = cache.get(clave_de(ev)) or {}
        m = manual.get(ev['titulo_en']) or {}
        if t:
            usado[clave_de(ev)] = t
            ev['cuenta_si'] = t.get('cuenta_si') or ''
            ev['importa'] = t.get('importa') or ''
            for l in ev['lineas']:
                # Las fechas las escribe el código ("antes del 31 de diciembre"); el modelo solo nombra lo demás.
                if not fecha_es(l['etiqueta']):
                    l['etiqueta_es'] = (t.get('lineas') or {}).get(l['id']) or l['etiqueta_es']
        ev['titulo'] = m.get('titulo') or sin_fecha_inventada(t.get('titulo'), ev['titulo_en'])
        ev['polaridad'] = m.get('polaridad') or t.get('polaridad') or ''
    return usado


def redactores(usado):
    """Quién redactó los textos que se publican: [{proveedor, modelo, desde, textos}]. Los textos guardados antes de
    registrar el proveedor (10 al 27-12-2026) son de Groq: en ese periodo GitHub Models contestó "OK" sin JSON en
    todas las corridas, y antes del 10-12-2026 no había textos guardados."""
    desde = {(n, m): d for n, _, m, _, d in C.PROVEEDORES}
    cuenta = {}
    for t in usado.values():
        k = (t.get('proveedor') or 'Groq', t.get('modelo') or 'openai/gpt-oss-120b')
        cuenta[k] = cuenta.get(k, 0) + 1
    return [dict(proveedor=p, modelo=m, desde=desde.get((p, m), ''), textos=n)
            for (p, m), n in sorted(cuenta.items(), key=lambda x: -x[1])]


# ---------- glosario: quién es quién y dónde queda cada lugar ----------
def glosa_de(ev, G):
    # Hasta N botones por tarjeta: actores y lugares, países poco conocidos, palabras, países sabidos.
    t = ev['titulo_en'].lower()
    omitir = set(G.get('omitir_paises') or [])
    ent = G.get('entradas') or []
    da = lambda x: bool(x.get('claves')) and re.search(x['claves'], t) is not None
    propios = [x['id'] for x in ent if x.get('tipo') in ('actor', 'lugar') and da(x)]
    porpais = {x['iso']: x for x in ent if x.get('tipo') == 'pais'}
    paises = [porpais[n] for n in ev['paises']
              if n in porpais and n not in omitir and not (porpais[n].get('no') and re.search(porpais[n]['no'], t))]
    ideas = [x['id'] for x in ent if x.get('tipo') == 'idea' and da(x)]
    orden = (propios + [p['id'] for p in paises if not p.get('sabido')] + ideas +
             [p['id'] for p in paises if p.get('sabido')])
    return orden[:int(G.get('max_por_tarjeta') or 3)]


def pon_glosario(eventos):
    # Liga cada evento con sus explicaciones (data/glosario.json) y devuelve solo las usadas.
    G = carga(DATOS / 'glosario.json')
    usadas = set()
    for ev in eventos:
        ev['glosa'] = glosa_de(ev, G) if G else []
        usadas.update(ev['glosa'])
    campos = ('t', 'q', 'd', 'tipo', 'iso', 'pt', 'ptn', 'c')
    return {x['id']: {k: x[k] for k in campos if k in x} for x in (G.get('entradas') or []) if x['id'] in usadas}


# ---------- principal ----------
def sitio_url():
    if os.environ.get('SITIO_URL'):
        return os.environ['SITIO_URL'].rstrip('/')
    repo = os.environ.get('GITHUB_REPOSITORY', '')
    if '/' in repo:
        dueno, nombre = repo.split('/', 1)
        return 'https://%s.github.io/%s' % (dueno.lower(), nombre)
    return ''


def main():
    print('Polymarket:')
    crudos = {}
    for slug in C.ETIQUETAS:
        for e in eventos_de(slug):
            if isinstance(e, dict) and e.get('id') is not None:
                crudos.setdefault(str(e['id']), e)
    validos = [x for x in (evento_de(e) for e in crudos.values()) if x]
    ruido = [x for x in validos if x['tipo'] == 'ruido']
    todos = [x for x in validos if x['tipo'] != 'ruido']
    por_sector = {}
    for ev in todos:
        por_sector.setdefault(ev['sector'], []).append(ev)
    eventos = []
    for sid, _ in C.SECTORES:
        grupo = sorted(por_sector.get(sid, []), key=lambda v: (not v['fijado'], -v['vol24'], -v['vol']))
        eventos += [v for v in grupo if v['tipo'] == 'catastrofe'][:C.MAX_EVENTOS_POR_SECTOR]
        eventos += [v for v in grupo if v['tipo'] == 'poder'][:C.MAX_PODER_POR_SECTOR]
    print('Eventos: %d crudos, %d válidos, %d fuera por tema, %d publicados' %
          (len(crudos), len(validos), len(ruido), len(eventos)))

    previo = sitio_url()
    if len(eventos) < C.MIN_EVENTOS_PARA_PUBLICAR:
        viejo = intenta(previo + '/data.json')
        if viejo and viejo.get('eventos'):
            escribe(SITIO / 'data.json', viejo)
            print('Pocos eventos: se conserva el último dato bueno.')
            return 0
        AVISOS.append('Pocos eventos en este ciclo; puede haber un problema con la fuente.')

    cache = carga(DATOS / 'textos.json')
    cache.update(intenta(previo + '/textos.json') or {})
    textos(eventos, cache)
    usado = aplica_textos(eventos, cache)
    glosario = pon_glosario(eventos)

    pob = poblacion()
    paises = {n: dict(es=p['es'], iso3=p['iso3'], pob=pob.get(p['iso3']), vol=0, vol24=0, n=0)
              for n, p in C.PAISES.items()}
    for ev in eventos:
        for n in ev['paises']:
            paises[n]['vol'] += ev['vol']
            paises[n]['vol24'] += ev['vol24']
            paises[n]['n'] += 1

    print('Titulares:')
    noticias = titulares({n for n, p in paises.items() if p['n']})
    if C.FOTOS:
        pon_fotos(noticias)

    cat = [e for e in eventos if e['tipo'] == 'catastrofe']
    pod = [e for e in eventos if e['tipo'] == 'poder']
    salida = dict(
        version=2, generado=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        pozo=dict(total=sum(e['vol'] for e in cat), d24=sum(e['vol24'] for e in cat),
                  eventos=len(cat), lineas=sum(len(e['lineas']) for e in cat),
                  poder=dict(total=sum(e['vol'] for e in pod), d24=sum(e['vol24'] for e in pod),
                             eventos=len(pod)),
                  fuera=dict(eventos=len(ruido), total=sum(e['vol'] for e in ruido))),
        sectores=[dict(id=s, nombre=n, nota=C.SECTOR_NOTAS.get(s, '')) for s, n in C.SECTORES],
        eventos=eventos, paises=paises, reloj=C.RELOJ, arsenales=C.ARSENALES,
        mientras_tanto=mientras_tanto(), sin_mercado=C.SIN_MERCADO, titulares=noticias,
        lecturas=[dict(grupo=g, obras=[dict(autor=a, titulo=t, anio=y, nota=n)
                                       for a, t, y, n in obras]) for g, obras in C.LECTURAS],
        metodo=dict(etiquetas=C.ETIQUETAS, min_volumen=C.MIN_VOLUMEN,
                    max_lineas=C.MAX_LINEAS_POR_EVENTO, max_eventos=C.MAX_EVENTOS_POR_SECTOR,
                    redactores=redactores(usado), horas_titulares=C.TITULARES_HORAS,
                    fuentes_titulares=[f for f, _ in C.FUENTES_TITULARES]),
        destacadas=dict(norte=C.NORTE_GLOBAL, por_grupo=C.DESTACADAS_POR_GRUPO),
        glosario=glosario,
        avisos=AVISOS,
    )
    escribe(SITIO / 'data.json', salida)
    escribe(SITIO / 'textos.json', usado)
    escribe(DATOS / 'textos.json', usado)
    escribe(SITIO / 'foto.json', dict(fecha=salida['generado'],
                                       lineas={l['id']: l['p'] for e in eventos for l in e['lineas']}))
    print('Textos generados en esta corrida: %d; publicados con "cuenta si" vacío: %d de %d'
          % (len(GENERADOS), sum(1 for e in eventos if not (e.get('cuenta_si') or '').strip()), len(eventos)))
    if DESCARTES:
        print('Textos descartados por cifras que no están en la fuente:', DESCARTES)
    for a in AVISOS:
        print('AVISO:', a)
    print('Listo: site/data.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
