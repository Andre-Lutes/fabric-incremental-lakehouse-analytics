"""Independent standard-library check of the fixed five-file demo (not a Spark runtime test)."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
import csv

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted((ROOT / 'data/raw').glob('sales_day_*.csv'))
HEADER = ['order_id', 'order_date', 'customer_id', 'product_id', 'quantity', 'unit_price', 'discount', 'payment_status', 'updated_at']
CENT = Decimal('0.01')

def check():
    counts, valid, rejected = {}, [], []
    for file in FILES:
        with file.open(newline='', encoding='utf-8-sig') as stream:
            reader = csv.DictReader(stream)
            assert reader.fieldnames == HEADER
            rows = list(reader)
        counts[file.name] = len(rows)
        for row in rows:
            row['source_file'] = file.name
            try:
                date.fromisoformat(row['order_date'])
                ts = datetime.fromisoformat(row['updated_at'])
                qty = int(row['quantity'])
                price = Decimal(row['unit_price']).quantize(CENT, rounding=ROUND_HALF_UP)
                disc = Decimal(row['discount']).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
                ok = (all(row[k].strip() for k in ('order_id','customer_id','product_id'))
                      and qty > 0 and price > 0 and 0 <= disc <= 1
                      and row['payment_status'] in ('Paid','Pending','Cancelled')
                      and (row['order_id'],file.name) != ('000001','sales_day_04.csv'))
            except (ValueError, TypeError, ArithmeticError):
                ok = False
            if not ok:
                rejected.append(row)
                continue
            gross = qty * price
            discount = (gross * disc).quantize(CENT, rounding=ROUND_HALF_UP)
            valid.append((row, (ts, int(file.stem.split('_')[-1]), file.name), gross, discount))
    groups = defaultdict(list)
    for item in valid: groups[item[0]['order_id']].append(item)
    latest = []
    for group in groups.values():
        key = max(item[1] for item in group)
        top = [item for item in group if item[1] == key]
        # On this dataset remaining ties are identical. If this changes, defer to Spark hash tie-breaker.
        assert all(item[0] == top[0][0] for item in top), 'Nonidentical final tie: use Spark hash rule'
        latest.append(top[0])
    gross = sum(item[2] for item in latest)
    discount = sum(item[3] for item in latest)
    net = gross - discount
    paid = sum(item[2]-item[3] for item in latest if item[0]['payment_status']=='Paid')
    status = Counter(item[0]['payment_status'] for item in latest)
    result = {'files': counts, 'raw':sum(counts.values()), 'valid':len(valid), 'rejected':len(rejected), 'deduplicated':len(valid)-len(latest), 'final':len(latest), 'status':dict(status), 'gross':str(gross), 'discount':str(discount), 'net':str(net), 'paid_revenue':str(paid)}
    assert list(counts.values()) == [100,105,106,5,1]
    assert (result['raw'],result['valid'],result['rejected'],result['deduplicated'],result['final']) == (317,310,7,53,257)
    assert status == {'Paid':116,'Pending':72,'Cancelled':69}
    assert (gross,discount,net,paid) == tuple(map(Decimal,['1184835.24','91515.84','1093319.40','508684.11']))
    assert '000001' not in groups
    correct = next(item[0] for item in latest if item[0]['order_id']=='O00001')
    assert (correct['source_file'], correct['quantity']) == ('sales_day_05.csv','2')
    return result

if __name__=='__main__':
    import json
    print(json.dumps(check(), indent=2))
    print('All fixed-sample checks passed.')
