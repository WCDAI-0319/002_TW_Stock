import unittest
from CODE.research.job4_factorial_accounting import decompose
from CODE.research import job4_factorial_accounting as accounting


class FactorialAccountingTests(unittest.TestCase):
    def test_main_pair_and_triple_effects_reconcile_without_double_counting(self):
        cells={(0,0,0):10.,(1,0,0):12.,(0,1,0):13.,(0,0,1):15.,
               (1,1,0):22.,(1,0,1):28.,(0,1,1):31.,(1,1,1):68.}
        effect=decompose(cells)
        self.assertEqual(effect,{(1,0,0):2.,(0,1,0):3.,(0,0,1):5.,
            (1,1,0):7.,(1,0,1):11.,(0,1,1):13.,(1,1,1):17.})
        self.assertEqual(sum(effect.values()),58.)

    def test_incomplete_cube_is_not_an_exhaustive_decomposition(self):
        with self.assertRaises(ValueError):decompose({(0,0,0):0.})

    def test_complementary_cubes_share_baseline_and_risk_only_cell(self):
        families=accounting.cube_mappings()
        a=families['RET20_SIZING_LIFECYCLE'];b=families['SELECT_SIZING_LIFECYCLE']
        self.assertEqual(a[(0,0,0)],'FRONT_MIDDLE_BACK')
        self.assertEqual(a[(0,1,1)],b[(0,1,1)])
        self.assertEqual(a[(1,0,0)],'RET20_TILT150__GLOBAL')
        self.assertEqual(b[(1,0,0)],'SELECT075__GLOBAL')
        for mapping in families.values():self.assertEqual(len(mapping),2**len(next(iter(mapping))))

    def test_two_factor_finalist_does_not_inherit_third_factor_synergy(self):
        effects={(1,0,0):2.,(0,1,0):3.,(0,0,1):5.,(1,1,0):7.,
                 (1,0,1):11.,(0,1,1):13.,(1,1,1):17.}
        self.assertEqual(accounting.substack_contributions(effects,(1,1,0)),[5.5,6.5,0.])

    def test_selected_two_factor_cube_is_exact_not_a_fake_three_factor_cube(self):
        cells={(0,0):10.,(1,0):12.,(0,1):13.,(1,1):22.}
        effects=decompose(cells)
        self.assertEqual(effects,{(1,0):2.,(0,1):3.,(1,1):7.})
        self.assertEqual(accounting.substack_contributions(effects,(1,1)),[5.5,6.5])
