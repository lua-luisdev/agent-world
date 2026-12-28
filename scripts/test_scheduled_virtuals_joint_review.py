import unittest
from scheduled_virtuals_joint_review import select_group, scenarios

class JointReviewTest(unittest.TestCase):
    def test_unique_group_and_conservative_gate(self):
        rows=[(str(i),'over_under_4_5','under_4_5','1.10','0.92','0.90') for i in range(1,11)]
        rows += [(str(i),'over_under_1_5','over_1_5','1.15','0.80','0.99') for i in range(1,11)]
        g=select_group(rows)
        self.assertEqual(len({r['id'] for r in g}),6)
        self.assertTrue(all(r['score']=='0.90' for r in g))
        self.assertAlmostEqual(scenarios(g)['independence_scenario'],0.9**6)
        self.assertAlmostEqual(scenarios(g)['frechet_lower'],0.4)
        self.assertFalse(scenarios(g)['strictly_certain'])
    def test_exact_odds_tie(self):
        rows=[(str(i),'m','s','1.10','0.90','0.90') for i in range(1,11)]
        rows.append(('10','m','s2','1.11','0.90','0.90'))
        self.assertEqual(select_group(rows)[0]['id'],'10')
    def test_insufficient(self):
        with self.assertRaises(ValueError):select_group([])
