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


if __name__ == '__main__':
    unittest.main()
