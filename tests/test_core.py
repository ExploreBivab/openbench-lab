import unittest
from openbench.core import read_csv, analyze, evaluate, Sample

def samples(*rows): return [Sample(*r) for r in rows]

class CoreTest(unittest.TestCase):
    def test_constant_load(self):
        r,p=analyze(samples((0,3,10),(3600,3,10)),reference_mah=20)
        self.assertAlmostEqual(r.delivered_mah,10)
        self.assertAlmostEqual(r.delivered_mwh,30)
        self.assertEqual(r.reference_capacity_delivered_pct,50)
        self.assertEqual(r.mean_current_ma,10)
        self.assertEqual(r.end_reason,"end_of_data")

    def test_crossing(self):
        r,p=analyze(samples((10,3,4),(110,2,8)),cutoff_v=2.5)
        self.assertEqual(r.duration_s,50)
        self.assertAlmostEqual(r.delivered_mah,250/3600)
        self.assertAlmostEqual(r.delivered_mwh,675/3600)
        self.assertEqual(p[-1],Sample(60,2.5,6))
        self.assertTrue(r.cutoff_reached)

    def test_duration_beats_cutoff(self):
        r,p=analyze(samples((100,3,10),(200,1,10)),cutoff_v=2,max_duration_s=25)
        self.assertEqual(r.end_reason,"duration_limit")
        self.assertEqual(p[-1],Sample(125,2.5,10))

    def test_cutoff_at_start(self):
        r,p=analyze(samples((10,2,4),(20,1.5,4)),cutoff_v=2)
        self.assertEqual(r.duration_s,0)
        self.assertEqual(r.delivered_mah,0)
        self.assertTrue(r.cutoff_reached)

    def test_tie_prefers_voltage(self):
        r,p=analyze(samples((0,3,1),(10,1,1)),2,5)
        self.assertEqual(r.end_reason,"voltage_cutoff")

    def test_irregular_intervals(self):
        r,p=analyze(samples((10,3,0),(20,3,10),(40,3,10)))
        self.assertAlmostEqual(r.delivered_mah,250/3600)

    def test_no_reference(self):
        r,_=analyze(samples((0,3,10),(100,3,10)))
        self.assertIsNone(r.reference_capacity_delivered_pct)

    def test_invalid_csv(self):
        for body in ("0,3,10\n0,2,10","0,nan,1\n1,2,1","0,3,-1\n1,2,1","0,3,1","0,3,1,4\n1,2,1"):
            with self.subTest(body=body),self.assertRaises(ValueError):
                read_csv("time_s,voltage_v,current_ma\n"+body)
        with self.assertRaises(ValueError): read_csv("time_s,voltage_v,voltage_v,current_ma\n0,3,3,1\n1,2,2,1")
        with self.assertRaises(ValueError): read_csv("a,b,c\n1,2,3\n2,3,4")
    def test_bom_and_extra_columns(self):
        self.assertEqual(len(read_csv("\ufefftime_s,voltage_v,current_ma,note\n0,3,1,ok\n1,2,1,ok")),2)
    def test_bad_options(self):
        for value in (0,-1,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                analyze(samples((0,3,1),(1,2,1)),cutoff_v=value)
    def test_roundoff_near_limit(self):
        r,_=analyze(samples((0,3.1,10),(2400,2.3,10),(3000,1.9,10)),2.2)
        self.assertTrue(evaluate(r,{"min_duration_s":2550})["passed"])
    def test_limits(self):
        r,_=analyze(samples((0,3,10),(3600,3,10)))
        self.assertTrue(evaluate(r,{"min_delivered_mah":10})["passed"])
        self.assertFalse(evaluate(r,{"min_duration_s":3601})["passed"])
        for limits in ({},{"fake":1},{"min_duration_s":True},{"min_duration_s":-1}):
            with self.assertRaises(ValueError): evaluate(r,limits)

    def test_estimated_soc_requires_inputs(self):
        data=samples((0,3.123,10),(3600,2.987,10))
        self.assertIsNone(analyze(data, reference_mah=20)[0].estimated_final_soc_pct)
        self.assertEqual(analyze(data, reference_mah=20, initial_soc_pct=100)[0].estimated_final_soc_pct,50)
        self.assertEqual(analyze(data, reference_mah=20, initial_soc_pct=80)[0].estimated_final_soc_pct,30)
        self.assertIsNone(analyze(data, reference_mah=5, initial_soc_pct=100)[0].estimated_final_soc_pct)
        for kwargs in ({"initial_soc_pct":100},{"reference_mah":20,"initial_soc_pct":101},{"reference_mah":20,"initial_soc_pct":-1}):
            with self.assertRaises(ValueError): analyze(data,**kwargs)

    def test_capacity_screening_boundaries(self):
        from openbench.core import capacity_grade
        for value,grade in [(None,"NOT EVALUATED"),(49.99,"NOT ACCEPTABLE"),(50,"PARTIALLY ACCEPTABLE"),(74.99,"PARTIALLY ACCEPTABLE"),(75,"PASS"),(80,"PASS")]:
            self.assertEqual(capacity_grade(value),grade)
        self.assertEqual(capacity_grade(79.99,80),"PARTIALLY ACCEPTABLE")
        data=samples((0,3.1234,10),(2880,2.5432,10))
        r,_=analyze(data,reference_mah=10,initial_soc_pct=100,capacity_pass_pct=80)
        self.assertEqual(r.capacity_grade,"PASS")
        self.assertEqual(r.estimated_final_soc_pct,20)
        self.assertEqual(r.reference_capacity_delivered_pct,80)
        with self.assertRaises(ValueError):
            analyze(data,capacity_pass_pct=50,capacity_partial_pct=75)
