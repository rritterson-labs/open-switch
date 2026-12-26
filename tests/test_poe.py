import unittest
from itertools import permutations
from tools.poe import (VARIANTS, SHORT, WIDTH, HEIGHT, cost, operating, routes,
                       check, design, schedule, check_service)


class Panel(unittest.TestCase):
    def test_geometry(self):
        for name in VARIANTS:
            u,n,d,nf = design(name)
            parts = check(name)
            self.assertEqual(len(parts), n*(11+nf))
            self.assertLessEqual(HEIGHT[u]+2.5, u*44.45)
            self.assertLessEqual(WIDTH+2*HEIGHT[u]+20,609.6)
            self.assertLessEqual(d+2*(HEIGHT[u]+20),914.4)
            self.assertEqual(len(routes(name)), 9*n)
            if u==1:
                check(name,33.5)
                with self.assertRaises(ValueError):
                    check(name,33.6)
        check(SHORT,53)
        with self.assertRaises(ValueError):
            check(SHORT,53.1)
        with self.assertRaises(ValueError):
            routes(SHORT,radius=35)
        with self.assertRaises(ValueError):
            routes("Single 1U",boot=75)

    def test_faceplate(self):
        from xml.etree import ElementTree
        from tools.enclosure import OUT
        drawing = ElementTree.parse(OUT/"poe-faceplates.svg")
        self.assertEqual(len(drawing.findall(".//{*}circle")), 96)
        for u,n in [(1,1),(1,2),(2,1),(2,2)]:
            inlet = (160 if n==2 else 218)*(36 if u==1 else 54)
            free = .90 if n==2 and u==1 else .60
            self.assertGreaterEqual(inlet*free, n*2500)
        self.assertLess(160*36*.6,5000)

    def test_mixed_and_link_budget(self):
        self.assertEqual(schedule().count(9),4)
        for clock in (600000000,675000000):
            self.assertTrue(check_service(clock))
        with self.assertRaises(ValueError):
            check_service(590000000)
        # Each local ASIC learns eight local addresses and the remote eight
        # through one inter-switch port. Check every ordered route.
        tables = [{mac:(mac%8+1 if mac//8 == i else 9) for mac in range(16)}
                  for i in range(2)]
        count = 0
        for src,dst in permutations(range(16),2):
            card = src//8
            if tables[card][dst]==9:
                card ^= 1
                count += 1
            self.assertEqual((card,tables[card][dst]),(dst//8,dst%8+1))
        self.assertEqual(count,128)
        self.assertEqual(8*25/100,2)

    def test_cost_and_power(self):
        self.assertEqual(cost(SHORT),(29680,32314))
        self.assertEqual(cost("OEM 2U"),(26845,29227))
        for name in VARIANTS:
            _,n,_,_ = design(name)
            dc,pd,pse,wall,_,lfm = operating(name)
            self.assertTrue(dc<pd<pse<wall)
            self.assertEqual(wall<=60,n==1)
            self.assertGreater(lfm,200)
            self.assertLess(operating(name,fraction=.2)[-1],200)
            self.assertGreater(operating(name,board=46)[3],60)

    def test_workbook(self):
        from zipfile import ZipFile
        from xml.etree import ElementTree
        from tools.enclosure import OUT
        with ZipFile(OUT/"poe-bom.xlsx") as book:
            for i,name in enumerate(VARIANTS,2):
                root = ElementTree.fromstring(book.read(f"xl/worksheets/sheet{i}.xml"))
                data = {cell.attrib["r"]:cell.findtext("{*}v") for cell in root.iterfind(".//{*}c")}
                self.assertEqual(tuple(round(100*float(data[k])) for k in ("D26","D27")), cost(name))
                self.assertEqual(data["D30"],"QUOTE NEEDED")
                self.assertEqual(sum(round(100*float(data[f"D{r}"])) for r in range(5,24)), cost(name)[0])
