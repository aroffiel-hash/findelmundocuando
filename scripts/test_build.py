import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402


class Numeros(unittest.TestCase):
    def test_momio(self):
        self.assertEqual(B.momio(0.33), '+203')
        self.assertEqual(B.momio(0.5), '+100')
        self.assertEqual(B.momio(2 / 3), '-200')
        self.assertEqual(B.momio(0), '')

    def test_precio(self):
        self.assertAlmostEqual(B.precio({'bestBid': 0.34, 'bestAsk': 0.40}), 0.37)
        self.assertEqual(B.precio({'bestBid': 0.1, 'bestAsk': 0.6, 'lastTradePrice': 0.2}), 0.2)
        self.assertEqual(B.precio({'outcomePrices': '["0.25","0.75"]'}), 0.25)
        self.assertIsNone(B.precio({}))


class Listas(unittest.TestCase):
    def test_regresiones(self):
        self.assertEqual(B.paises_de('Will "Wildwood" be nominated at the 99th Academy Awards?'), [])
        self.assertEqual(B.paises_de('Housing crisis for a couple in New Mexico'), [])
        self.assertEqual(B.paises_de('Will the Ottawa Senators win in Las Vegas?'), [])

    def test_paises(self):
        self.assertEqual(B.paises_de('Will Israel strike Iran before March?'), ['376', '364'])
        self.assertEqual(B.paises_de('South Sudan ceasefire by June?'), ['728'])
        self.assertEqual(B.paises_de('Will Somalia hold elections?'), ['706'])

    def test_sectores(self):
        self.assertEqual(B.sector_de('Will Israel strike Iran?', ['376', '364']), 'asia-occidental')
        self.assertEqual(B.sector_de('Will Russia use a nuclear weapon?', ['643']), 'nuclear')
        self.assertEqual(B.sector_de('Will the Fed cut rates in January?', []), 'economia')
        self.assertEqual(B.sector_de('Will Trump impose tariffs on Mexico?', ['840', '484']), 'america-latina')
        self.assertEqual(B.sector_de('Will Trump sign the bill?', ['840']), 'eeuu')


class Tipos(unittest.TestCase):
    def test_catastrofe(self):
        for q in ('Will the U.S. invade Iran before 2027?', 'Sudan civil war ceasefire by...?',
                  'Russia nuclear test by...?', 'New pandemic in 2026?', 'US recession by end of 2026?',
                  'Kharg Island no longer under Iranian control by...?', 'Cuban regime falls by...?'):
            self.assertEqual(B.tipo_de(q), 'catastrofe', q)

    def test_poder(self):
        for q in ('Putin out as President of Russia by...?', 'Next French Presidential Election',
                  'Prime Minister of Israel after the next election?', 'Nigerian Presidential Election Winner'):
            self.assertEqual(B.tipo_de(q), 'poder', q)

    def test_ruido(self):
        for q in ('Fed Decision in January?', 'H100 average rental price in January 2027?',
                  'Bauchi, Nigeria Governor Election Winner', 'Which company has best AI model end of 2026?',
                  'Next Israeli Minister of Interior?', 'French presidential odds leader on December 31?',
                  'Will Trump rename an ocean by...?', 'Will Jane Doe enter the race by June?'):
            self.assertEqual(B.tipo_de(q), 'ruido', q)

    def test_fechas(self):
        self.assertEqual(B.fecha_es('January 31, 2027'), '31 de enero de 2027')
        self.assertEqual(B.fecha_es('December 11'), '11 de diciembre')
        self.assertEqual(B.fecha_es('June 2027'), 'junio de 2027')
        self.assertEqual(B.fecha_es('Gadi Eisenkot'), '')
        self.assertEqual(B.con_plazo('Houthis enter Aden by...?', '31 de diciembre de 2026'), 'antes del 31 de diciembre de 2026')
        self.assertEqual(B.con_plazo('Israel x Iran ceasefire continues through...?', '11 de diciembre'), 'hasta el 11 de diciembre')
        self.assertEqual(B.con_plazo('US recession by...?', 'junio de 2027'), 'antes de junio de 2027')
        self.assertEqual(B.con_plazo('Nigerian Presidential Election Winner', ''), '')


class Glosario(unittest.TestCase):
    G = B.carga(B.DATOS / 'glosario.json')

    def test_archivo(self):
        ids = [x['id'] for x in self.G['entradas']]
        self.assertEqual(len(ids), len(set(ids)))
        for x in self.G['entradas']:
            self.assertTrue(x['t'] and x['q'] and x['d'], x['id'])
            if x.get('claves'):
                B.re.compile(x['claves'])

    def test_liga(self):
        g = lambda titulo, paises: B.glosa_de(dict(titulo_en=titulo, paises=paises), self.G)
        self.assertEqual(g('Houthis enter Aden by...?', ['887']), ['huties', 'aden', 'p-887'])
        self.assertEqual(g('Will China invade Taiwan by end of 2026?', ['156', '158']), ['p-158', 'invadir', 'p-156'])
        self.assertEqual(g('US strike on Mexico by...?', ['484', '840']), ['ataque'])
        self.assertEqual(g('Nguesso out as President of the Republic of the Congo by December 31, 2026?', ['180']), [])
        self.assertEqual(g('Tshisekedi out as President of the DRC by December 31, 2026?', ['180']), ['p-180'])


class Modelo(unittest.TestCase):
    def test_fecha_inventada(self):
        f = B.sin_fecha_inventada
        self.assertEqual(f('¿Invadirá Rusia a un país de la OTAN antes del 31 de diciembre de 2025?', 'Will Russia invade a NATO country by...?'), '¿Invadirá Rusia a un país de la OTAN?')
        self.assertEqual(f('¿Firmará Ucrania un acuerdo de paz con Rusia antes de la fecha indicada?', 'Ukraine signs peace deal with Russia by...?'), '¿Firmará Ucrania un acuerdo de paz con Rusia?')
        self.assertEqual(f('¿Quedará libre Bolsonaro antes del 31 de marzo de 2027?', 'Jair Bolsonaro released from custody by March 31, 2027?'), '¿Quedará libre Bolsonaro antes del 31 de marzo de 2027?')
        self.assertEqual(f(None, 'x'), '')

    def test_fechas_por_codigo(self):
        ev = dict(id='1', titulo_en='Houthis enter Aden by...?', letra='', lineas=[dict(id='a', etiqueta='December 31, 2026', etiqueta_es='antes del 31 de diciembre de 2026'), dict(id='b', etiqueta='Marine Le Pen', etiqueta_es='Marine Le Pen')])
        cache = {B.clave_de(ev): dict(titulo='¿Entran antes del 1 de enero de 2020?', cuenta_si='x', importa='y', polaridad='escalada', lineas={'a': '31 dic 2026', 'b': 'Le Pen'})}
        B.aplica_textos([ev], cache)
        self.assertEqual(ev['lineas'][0]['etiqueta_es'], 'antes del 31 de diciembre de 2026')
        self.assertEqual(ev['lineas'][1]['etiqueta_es'], 'Le Pen')


class Titulares(unittest.TestCase):
    def test_paises_en_espanol(self):
        self.assertEqual(B.paises_titular('Israel bombardea el sur de Líbano'), ['376', '422'])
        self.assertEqual(B.paises_titular('Ataque iraní contra una base'), ['364'])
        self.assertEqual(B.paises_titular('Incendios en Nuevo México'), [])

    def test_relevante(self):
        self.assertIsNotNone(B.relevante('Rusia prueba un misil con capacidad nuclear'))
        self.assertIsNotNone(B.relevante('Sudan ceasefire talks collapse'))
        self.assertIsNone(B.relevante('El Real Madrid remonta y gana'))
        self.assertIsNone(B.relevante('Trump firma una orden sobre vivienda'))
        self.assertIsNone(B.relevante('Irán vence a Irak en el partido de fútbol'))
        self.assertIsNone(B.relevante('Iraq bans Grand Theft Auto VI'))

    def test_rss(self):
        rss = ('<rss><channel><title>Canal</title><item><title><![CDATA[Uno &amp; dos]]></title>'
               '<link>https://ejemplo.org/a</link><pubDate>Wed, 09 Dec 2026 10:00:00 GMT</pubDate></item>'
               '<item><title>Sin enlace bueno</title><link>javascript:alert(1)</link></item>'
               '</channel></rss>').encode('utf-8')
        filas = B.leer_rss(rss)
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0][0], 'Uno & dos')
        self.assertEqual(filas[0][1], 'https://ejemplo.org/a')
        self.assertEqual(filas[0][2].year, 2026)
        atom = ('<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Tres</title>'
                '<link href="https://ejemplo.org/b"/><updated>2026-12-09T10:00:00Z</updated></entry></feed>'
                ).encode('utf-8')
        self.assertEqual(B.leer_rss(atom)[0][:2], ('Tres', 'https://ejemplo.org/b'))

    def test_foto(self):
        self.assertEqual(B.foto_en('<meta property="og:image" content="https://m.org/a.jpg?w=1200&amp;h=630">'),
                         'https://m.org/a.jpg?w=1200&h=630')
        self.assertEqual(B.foto_en("<meta content='//m.org/b.jpg' property='og:image'>"), 'https://m.org/b.jpg')
        self.assertEqual(B.foto_en('<meta name="twitter:image" content="http://m.org/c.png">'), 'https://m.org/c.png')
        self.assertEqual(B.foto_en('<meta property="og:image" content="javascript:alert(1)">'), '')
        self.assertEqual(B.foto_en('<p>sin imagen</p>'), '')



class Redactores(unittest.TestCase):
    def test_proveedores_desde_config(self):
        import os
        antes = os.environ.pop('GROQ_API_KEY', None)
        try:
            self.assertEqual(B.proveedores(), [])
            os.environ['GROQ_API_KEY'] = 'x'
            self.assertEqual([p[0] for p in B.proveedores()], [n for n, *_ in B.C.PROVEEDORES])
        finally:
            os.environ.pop('GROQ_API_KEY', None)
            if antes is not None:
                os.environ['GROQ_API_KEY'] = antes

    def test_redactores_cuenta_y_fecha(self):
        usado = {'a': {'titulo': 't'}, 'b': {'proveedor': 'Groq', 'modelo': 'openai/gpt-oss-120b'},
                 'c': {'proveedor': 'Otro', 'modelo': 'm'}}
        r = B.redactores(usado)
        self.assertEqual(r[0], dict(proveedor='Groq', modelo='openai/gpt-oss-120b', desde='2026-12-10', textos=2))
        self.assertEqual(r[1]['desde'], '')


class Pausas(unittest.TestCase):
    def test_espera_para_llamar(self):
        # presupuesto: 75 % de 8 mil = 6 mil tokens en cualquier minuto
        self.assertEqual(B.espera_para_llamar([], 0), 0)
        self.assertEqual(B.espera_para_llamar([(0, 3000)], 1), 0)                 # 3,000 + 3,000 previstos caben
        self.assertEqual(B.espera_para_llamar([(0, 3000), (1, 2500)], 2), 58)     # hasta que salga la primera
        self.assertEqual(B.espera_para_llamar([(0, 3000), (1, 2500)], 70), 0)     # ya pasó el minuto
        self.assertEqual(B.espera_para_llamar([(0, 7000)], 5), 55)                # una sola llamada enorme

    def test_cuatro_llamadas_no_pasan_de_8_mil_tokens_por_minuto(self):
        import os
        eventos = [dict(id=str(i), tipo='otro', vol24=100 - i, titulo_en='T%d' % i, letra='Rules %d' % i, lineas=[])
                   for i in range(B.C.LOTE * B.C.MAX_LLAMADAS)]
        usos, hechas, ahora = [3000, 2500, 3500, 3000], [], [0.0]

        def redacta(proveedor, entrada):
            ahora[0] += 2                                    # cada llamada tarda 2 s
            hechas.append((ahora[0], usos[len(hechas)]))
            B.USO['tokens'] = hechas[-1][1]
            return {'eventos': [dict(id=e['id'], titulo='Título', cuenta_si='', importa='') for e in entrada]}

        def dormir(s):
            ahora[0] += s
        antes_redacta, antes_llave = B.redacta, os.environ.get('GROQ_API_KEY')
        B.redacta, os.environ['GROQ_API_KEY'] = redacta, 'x'
        try:
            cache = {}
            B.textos(eventos, cache, dormir=dormir, reloj=lambda: ahora[0])
        finally:
            B.redacta = antes_redacta
            if antes_llave is None:
                del os.environ['GROQ_API_KEY']
            else:
                os.environ['GROQ_API_KEY'] = antes_llave
        self.assertEqual((len(cache), len(hechas)), (24, 4))
        for t0, _ in hechas:                                 # en ningún minuto se pasa del límite
            self.assertLessEqual(sum(u for t, u in hechas if t0 <= t < t0 + 60), B.C.TOKENS_POR_MINUTO)
        self.assertLess(ahora[0], 200)                       # y la corrida no se alarga más de unos minutos


class FormatoInvalido(unittest.TestCase):
    """Un JSON inválido no descarta al proveedor: un reintento del lote y, si vuelve a fallar, los demás lotes siguen.
    Un 401, 403 o 429 sí lo descarta para toda la corrida."""

    def corre(self, respuestas, lotes=3):
        import os
        eventos = [dict(id=str(i), tipo='otro', vol24=100 - i, titulo_en='T%d' % i, letra='Rules %d' % i, lineas=[])
                   for i in range(B.C.LOTE * lotes)]
        self.pedidos = []

        def redacta(proveedor, entrada):
            self.pedidos.append([e['id'] for e in entrada])
            r = respuestas.pop(0)
            if isinstance(r, Exception):
                raise r
            return {'eventos': [dict(id=e['id'], titulo='Título', cuenta_si='', importa='') for e in entrada]}
        antes = (B.redacta, os.environ.get('GROQ_API_KEY'), list(B.AVISOS))
        B.redacta, os.environ['GROQ_API_KEY'] = redacta, 'x'
        del B.AVISOS[:]
        try:
            cache = {}
            B.textos(eventos, cache, dormir=lambda s: None, reloj=lambda: 0)
            return cache, list(B.AVISOS)
        finally:
            B.redacta = antes[0]
            B.AVISOS[:] = antes[2]
            if antes[1] is None:
                del os.environ['GROQ_API_KEY']
            else:
                os.environ['GROQ_API_KEY'] = antes[1]

    def http(self, codigo):
        import urllib.error
        return urllib.error.HTTPError('https://x', codigo, 'x', {}, None)

    def test_json_invalido_se_reintenta_una_vez(self):
        cache, avisos = self.corre([ValueError("Expecting ',' delimiter"), 'ok', 'ok', 'ok'])
        self.assertEqual(len(cache), 18)                       # los tres lotes tienen texto
        self.assertEqual(self.pedidos[0], self.pedidos[1])     # el reintento es del mismo lote
        self.assertEqual(avisos, [])

    def test_dos_fallos_de_formato_saltan_el_lote_y_siguen(self):
        cache, avisos = self.corre([ValueError('JSON'), self.http(400), 'ok', 'ok'])
        self.assertEqual(len(cache), 12)                       # el primer lote queda sin texto; los otros dos, sí
        self.assertEqual(len(self.pedidos), 4)
        self.assertEqual(len(avisos), 1)
        self.assertIn('formato inválido dos veces', avisos[0])

    def test_401_403_y_429_descartan_al_proveedor(self):
        for codigo in (401, 403, 429):
            cache, avisos = self.corre([self.http(codigo), 'ok', 'ok'])
            self.assertEqual((len(cache), len(self.pedidos)), (0, 1), codigo)
            self.assertIn('HTTP Error %d' % codigo, avisos[0])
        cache, avisos = self.corre(['ok', self.http(429), 'ok'])
        self.assertEqual((len(cache), len(self.pedidos)), (6, 2))   # lo ya generado se conserva

    def test_es_de_formato(self):
        self.assertTrue(B.es_de_formato(ValueError('x')))
        self.assertTrue(B.es_de_formato(KeyError('choices')))
        self.assertTrue(B.es_de_formato(self.http(400)))
        for codigo in (401, 403, 429, 500, 503):
            self.assertFalse(B.es_de_formato(self.http(codigo)))
        self.assertFalse(B.es_de_formato(TimeoutError()))

    def test_redacta_pide_modo_json_y_exige_la_lista(self):
        visto = {}

        def pedir(url, cuerpo, cabeceras, espera):
            visto['cuerpo'] = B.json.loads(cuerpo)
            return {'choices': [{'message': {'content': visto['respuesta']}}], 'usage': {'total_tokens': 1234}}
        antes = B.pedir
        B.pedir = pedir
        try:
            visto['respuesta'] = '{"eventos": [{"id": "1"}]}'
            obj = B.redacta(('Groq', 'https://x', 'm', 'llave', {}), [])
            self.assertEqual(obj['eventos'][0]['id'], '1')
            self.assertEqual(visto['cuerpo']['response_format'], {'type': 'json_object'})
            self.assertEqual(B.USO['tokens'], 1234)
            visto['respuesta'] = '{"otra": 1}'
            with self.assertRaises(ValueError):
                B.redacta(('Groq', 'https://x', 'm', 'llave', {}), [])
        finally:
            B.pedir = antes


class Limpio(unittest.TestCase):
    F = 'Resolves Yes by December 31, 2026, 11:59 PM ET if ten countries sign; 1,000 troops.'

    def test_hora_en_24_h_y_miles(self):
        self.assertTrue(B.limpio('Antes de las 23:59 del 31 de diciembre de 2026.', self.F))
        self.assertTrue(B.limpio('Si firman 10 países y hay 1000 soldados.', self.F))
        self.assertTrue(B.limpio('Con 1.000 soldados.', self.F))

    def test_decimales_no_se_concatenan(self):
        f = 'December 15, 2026'
        self.assertEqual(B.limpio('1.5 millones', f), '')
        self.assertEqual(B.limpio('20.26', f), '')
        self.assertEqual(B.limpio('Antes del 20 de diciembre.', f), '')
        self.assertTrue(B.limpio('Antes del 15 de diciembre de 2026.', f))

    def test_miles_solo_de_tres_en_tres(self):
        self.assertTrue(B.limpio('12.500 personas', 'at least 12,500 people'))
        self.assertEqual(B.limpio('1.25 personas', 'at least 125 people'), '')

    def test_hora_como_unidad(self):
        f = 'by December 31, 2026, 11:59 PM ET'
        self.assertTrue(B.limpio('Antes de las 23:59 del 31 de diciembre de 2026.', f))
        self.assertTrue(B.limpio('Antes de las 11:59 p. m. del 31 de diciembre de 2026.', f))
        self.assertEqual(B.limpio('Antes de las 23 horas del 31 de diciembre.', f), '')
        self.assertEqual(B.limpio('Antes de las 22:59 del 31 de diciembre.', f), '')

    def test_cifra_inventada(self):
        self.assertEqual(B.limpio('Antes del 15 de enero de 2027.', self.F), '')

    def test_recorte_con_puntos(self):
        t = B.limpio('palabra ' * 60, self.F, 40)
        self.assertTrue(t.endswith('…') and len(t) <= 40)

if __name__ == '__main__':
    unittest.main()
