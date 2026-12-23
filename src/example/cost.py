"""Estimate what each of the nine methods does to an AI bill, alone and combined.

    python3 src/example/cost.py                        the invented workload
    python3 src/example/cost.py --workload mine.json   your own numbers
    python3 src/example/cost.py --combine 1,2,3,7      choose which methods to combine

Needs only Python 3.9 or later. Prices are in prices.json: check the date in it first.
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {1: 'Shorter prompts', 2: 'Shorter answers', 3: 'Prompt caching', 4: 'Answer caching', 5: 'Smaller model',
         6: 'Routing', 7: 'Batching', 8: 'Fine-tuned model', 9: 'Own servers'}


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def request_cost(price, fixed, variable, output, cache_hits=None):
    """Dollars for one request. With caching, the fixed part is read on a hit and written on a miss."""
    if cache_hits is None:
        fixed_price = price['input']
    else:
        fixed_price = cache_hits * price['cache_read'] + (1 - cache_hits) * price['cache_write']
    return (fixed * fixed_price + variable * price['input'] + output * price['output']) / 1e6


def estimate(work, prices, methods=()):
    """Monthly bill, tasks solved, and the bill plus the cost of failures, with the given methods switched on."""
    on, m = set(methods), {int(k): v for k, v in work['methods'].items()}
    if {8, 9} <= on:
        raise ValueError('methods 8 and 9 both replace the provider, so choose one')
    if not on <= set(NAMES):
        raise ValueError('methods are numbered 1 to 9')
    fixed, variable, output = work['fixed_tokens'], work['variable_tokens'], work['output_tokens']
    if 1 in on:
        fixed, variable = m[1]['fixed_tokens'], m[1]['variable_tokens']
    if 2 in on:
        output = m[2]['output_tokens']
    paid = work['requests']                                  # requests that reach a model
    if 4 in on:
        paid *= 1 - m[4]['hit_rate']
    main = prices['models'][m[5]['model'] if 5 in on else work['model']]
    hits = m[3]['hit_rate'] if 3 in on else None
    each = request_cost(main, fixed, variable, output, hits)
    if 6 in on:
        easy = request_cost(prices['models'][m[6]['easy_model']], fixed, variable, output, hits)
        each = m[6]['easy_share'] * easy + (1 - m[6]['easy_share']) * each
    if 7 in on:
        each *= 1 - m[7]['share_that_can_wait'] * prices['batch_discount']
    if 6 in on:                                              # the router itself cannot wait
        each += m[6]['router_tokens'] * prices['models'][m[6]['router_model']]['input'] / 1e6
    bill = paid * each
    if 8 in on:
        bill = bill * (1 - m[8]['share']) + m[8]['training_and_labels'] / m[8]['months'] + m[8]['hosting_per_month']
    if 9 in on:
        bill = m[9]['servers_per_month'] + m[9]['people_per_month']
    lost = sum(m[i]['points_lost'] for i in on if i != 4) / 100
    if 4 in on:
        lost += m[4]['hit_rate'] * m[4]['wrong_hits']
    solved = max(0.0, work['solved'] - lost)
    failures = work['requests'] * (1 - solved)
    return {'bill': bill, 'solved': solved, 'per_solved': bill / (work['requests'] * solved) if solved else float('inf'),
            'total': bill + failures * work['cost_of_a_failure']}


def points_you_can_lose(work, saving):
    """How far the share of solved tasks may fall, in points, before failures eat the whole saving."""
    return 100 * saving / (work['requests'] * work['cost_of_a_failure'])


def report(work, prices, combine):
    base = estimate(work, prices)
    line = lambda name, r: (f"{name:<20}{r['bill']:>9,.0f}{(1 - r['bill'] / base['bill']):>8.0%}{r['solved']:>9.1%}"
                            f"{points_you_can_lose(work, base['bill'] - r['bill']):>10.1f}{r['total'] - base['total']:>+12,.0f}")
    out = [f"{work['requests']:,} requests a month, {work['model']}, prices checked {prices['checked']}", '',
           f"{'':<20}{'AI bill':>9}{'Saved':>8}{'Solved':>9}{'Can lose':>10}{'Total cost':>12}",
           f"{'':<20}{'$/month':>9}{'':>8}{'':>9}{'points':>10}{'change, $':>12}", line('Today', base)]
    out += [line(f'{i}. {NAMES[i]}', estimate(work, prices, [i])) for i in NAMES]
    both = estimate(work, prices, combine)
    added = sum(1 - estimate(work, prices, [i])['bill'] / base['bill'] for i in combine)
    out += ['', line('Combined ' + ','.join(map(str, combine)), both),
            f"Added up, those savings come to {added:.0%}. Together they save {1 - both['bill'] / base['bill']:.0%}.",
            '', f"Total cost = the bill + ${work['cost_of_a_failure']:.2f} for every task that is not solved.",
            'Can lose = how far "Solved" may fall before the failures eat the saving.']
    return '\n'.join(out)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--workload', default=os.path.join(HERE, 'workload.json'))
    a.add_argument('--prices', default=os.path.join(HERE, 'prices.json'))
    a.add_argument('--combine', default='1,2,3,4,6,7')
    o = a.parse_args()
    try:
        print(report(load(o.workload), load(o.prices), [int(x) for x in o.combine.split(',')]))
    except ValueError as e:
        a.error(str(e))
