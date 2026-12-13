import unittest
from calculations import analyze_business

class FinanceTests(unittest.TestCase):
    def test_financials_and_scenarios(self):
        r = analyze_business({"clients_per_month":100,"average_check":1000,"margin_percent":40,"fixed_costs":20000,"return_rate_percent":20})
        self.assertEqual((r["revenue"],r["direct_costs"],r["gross_profit"],r["estimated_profit"]),(100000,60000,40000,20000))
        self.assertEqual(r["scenarios"]["margin_5pp"]["estimated_profit"],25000)
    def test_zero_and_invalid(self):
        self.assertEqual(analyze_business({"clients_per_month":0,"average_check":0,"margin_percent":0,"fixed_costs":0,"return_rate_percent":0})["revenue"],0)
        with self.assertRaises(ValueError): analyze_business({"clients_per_month":1,"average_check":1,"margin_percent":101,"fixed_costs":0,"return_rate_percent":0})

    def test_repeat_customer_scenario_does_not_invent_orders(self):
        r = analyze_business({"clients_per_month":50,"average_check":1000,"margin_percent":30,"fixed_costs":0,"return_rate_percent":20})
        base = r["scenarios"]["repeat_pp10"]
        self.assertEqual(base["revenue"], r["revenue"])
        self.assertEqual(base["estimated_profit"], r["estimated_profit"])

if __name__ == "__main__": unittest.main()
