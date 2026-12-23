import copy, unittest
import cost

WORK, PRICES = cost.load(cost.HERE + '/workload.json'), cost.load(cost.HERE + '/prices.json')
bill = lambda *m: cost.estimate(WORK, PRICES, m)['bill']


class CostTest(unittest.TestCase):
    def test_baseline_by_hand(self):
        # 7,500 tokens in at $4 and 500 out at $20 per million is 4 cents, 300,000 times
        self.assertAlmostEqual(bill(), 12000)

    def test_official_worked_example(self):
        # Anthropic's pricing page: 40,000 cached, 10,000 uncached and 15,000 output tokens on Opus 5.6
        p = PRICES['models']['Claude Opus 5.6']
        self.assertAlmostEqual(cost.request_cost(p, 40000, 10000, 15000, 1.0), 0.348)

    def test_caching_by_hand(self):
        # 6,000 fixed tokens: 90% read at $0.20, 10% written at $5
        self.assertAlmostEqual(bill(3), 300000 * (6000 * (.9 * .2 + .1 * 5) + 1500 * 4 + 500 * 20) / 1e6)

    def test_caching_without_hits_costs_more(self):
        w = copy.deepcopy(WORK); w['methods']['3']['hit_rate'] = 0
        self.assertGreater(cost.estimate(w, PRICES, [3])['bill'], bill())

    def test_batching_only_discounts_what_can_wait(self):
        self.assertAlmostEqual(bill(7), 12000 * (1 - .25 * .5))

    def test_savings_overlap(self):
        c = [1, 2, 3, 4, 6, 7]
        self.assertGreater(sum(12000 - bill(i) for i in c), 12000 - bill(*c))
        self.assertGreater(bill(*c), 0)

    def test_break_even_matches_total_cost(self):
        w = copy.deepcopy(WORK)
        w['methods']['5']['points_lost'] = cost.points_you_can_lose(WORK, bill() - bill(5))
        self.assertAlmostEqual(cost.estimate(w, PRICES, [5])['total'], cost.estimate(w, PRICES)['total'])

    def test_own_servers_do_not_get_cheaper_with_less_traffic(self):
        w = copy.deepcopy(WORK); w['requests'] = 30000
        self.assertEqual(cost.estimate(w, PRICES, [9])['bill'], bill(9))
        self.assertGreater(cost.estimate(w, PRICES, [9])['bill'], cost.estimate(w, PRICES)['bill'])

    def test_fine_tuning_and_own_servers_do_not_combine(self):
        with self.assertRaises(ValueError):
            bill(8, 9)


if __name__ == '__main__':
    unittest.main()
