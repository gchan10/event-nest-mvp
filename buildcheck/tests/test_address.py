import unittest

from buildcheck.address import (AddressError, address_matches, municipality_gate, parse_address,
                                split_assessor_street)


class TestParse(unittest.TestCase):
    def test_basic(self):
        p = parse_address("33 School Street")
        self.assertEqual((p.number, p.street, p.unit), ("33", "SCHOOL ST", None))

    def test_unit_and_punctuation(self):
        p = parse_address("7 Springfield St., #2")
        self.assertEqual((p.number, p.street, p.unit), ("7", "SPRINGFIELD ST", "2"))
        self.assertEqual(parse_address("12 Oak Avenue Unit 3B").unit, "3B")

    def test_directional_and_suffix(self):
        self.assertEqual(parse_address("5 North Main Road").street, "N MAIN RD")

    def test_requires_number(self):
        for bad in ["", "   ", "School St", "Newton"]:
            with self.assertRaises(AddressError):
                parse_address(bad)


class TestMatch(unittest.TestCase):
    def test_exact(self):
        self.assertTrue(address_matches(parse_address("96 Olde Field Rd"), "96", "OLDE FIELD RD"))
        self.assertFalse(address_matches(parse_address("98 Olde Field Rd"), "96", "OLDE FIELD RD"))
        self.assertFalse(address_matches(parse_address("96 Olde Field Rd"), None, "OLDE FIELD RD"))

    def test_range(self):
        p = parse_address("246 Walnut St")
        self.assertTrue(address_matches(p, "246-254", "WALNUT ST"))
        self.assertTrue(address_matches(parse_address("250 Walnut St"), "246-254", "WALNUT ST"))
        self.assertFalse(address_matches(parse_address("247 Walnut St"), "246-254", "WALNUT ST"))  # other side
        self.assertFalse(address_matches(parse_address("256 Walnut St"), "246-254", "WALNUT ST"))

    def test_newton_village_code(self):
        self.assertEqual(split_assessor_street("LAKE AVE  AUB"), ("LAKE AVE", "AUB"))
        self.assertEqual(split_assessor_street("LAKE AVE"), ("LAKE AVE", None))
        self.assertTrue(address_matches(parse_address("22 Lake Ave"), "22", "LAKE AVE  AUB"))


class TestGate(unittest.TestCase):
    def test_supported(self):
        self.assertEqual(municipality_gate("newton")[1]["town_id"], 207)
        self.assertEqual(municipality_gate(" Cambridge ")[1]["town_id"], 49)
        self.assertEqual(municipality_gate("West Newton")[0], "NEWTON")

    def test_boston_excluded(self):
        with self.assertRaisesRegex(AddressError, "Boston is excluded"):
            municipality_gate("Boston")

    def test_unsupported(self):
        for m in ["Somerville", "Brookline", "", None]:
            with self.assertRaisesRegex(AddressError, "not supported"):
                municipality_gate(m)

    def test_ambiguous_village(self):
        with self.assertRaisesRegex(AddressError, "spans"):
            municipality_gate("Chestnut Hill")


if __name__ == "__main__":
    unittest.main()
