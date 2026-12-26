import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from tools.enclosure import BOM, totals, OUT
from tools.market import cooling, ny


class Enclosure(unittest.TestCase):
    def test_prices_and_workbook(self):
        self.assertEqual(totals(), (26809, 19615, 29188, 811))
        self.assertEqual(ny(19615), 21356)
        self.assertEqual(ny(26809+745), 29999)
        self.assertGreaterEqual(ny(26809+746), 30000)
        with ZipFile(OUT/"enclosure-bom.xlsx") as book:
            xml = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
        values = {cell.attrib['r']: cell.findtext('{*}v') for cell in xml.iterfind('.//{*}c')}
        for i, (_, _, q, c, *_) in enumerate(BOM, 5):
            self.assertEqual(round(float(values[f"E{i}"])*100), q*c)
        self.assertEqual([round(float(values[f"E{i}"])*100) for i in range(23,28)],
                         [19615, 21356, 26809, 29188, 811])

    def test_concept_bounds(self):
        self.assertLess(376+220, 609.6)
        self.assertLess(max(242, 96*2), 304.8)
        self.assertLess(200+2*74+2*12, 376)
        self.assertAlmostEqual(240-4-167.64-26-1, 41.36)
        self.assertGreater(180*25*.6, 2500)
        velocity, rise, wall = cooling(.25, load=37.2+1)
        self.assertAlmostEqual(wall, 47.2)
        self.assertAlmostEqual(rise, 12.1, places=1)
        self.assertGreater(velocity, 200)
