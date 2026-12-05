import unittest
from buildcheck.screening import state_size_screen
class TestScreen(unittest.TestCase):
    def test_cap(self): self.assertEqual(state_size_screen(2400,900)['state_size_threshold_sqft'],900)
    def test_half(self): self.assertEqual(state_size_screen(1200,700)['size_screen'],'above_state_size_threshold')
    def test_unknown(self): self.assertEqual(state_size_screen(None,700)['size_screen'],'unknown')
    def test_invalid(self):
        for x in [-1,0,float('nan'),True]:
            with self.assertRaises(ValueError): state_size_screen(x,700)
    def test_no_approval(self): self.assertEqual(state_size_screen(2000,500)['eligibility'],'not_determined')
if __name__=='__main__': unittest.main()
