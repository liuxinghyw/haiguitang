import json, os, time, datetime, urllib.request, urllib.error

NS = 'haiguitang-soup'
VER_BASE = ['3.5.5', '3.5.6', '3.5.7', '3.5.8', '3.5.9']
OUT = 'stats.json'

def get(key):
    url = f'https://abacus.jasoncameron.dev/get/{NS}/{key}'
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=12) as r:
                return int(json.load(r).get('value') or 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if e.code == 429:
                time.sleep(15)
                continue
            time.sleep(3)
        except Exception:
            time.sleep(3)
    return None

prev = {}
if os.path.exists(OUT):
    try:
        prev = json.load(open(OUT))
    except Exception:
        prev = {}

today = datetime.datetime.utcnow().date()
days = {}
for i in range(29, -1, -1):
    d = today - datetime.timedelta(days=i)
    k = d.isoformat()
    v = get(f'daily-{k}')
    time.sleep(1.5)
    if v is None:
        v = (prev.get('days') or {}).get(k, 0)
    days[k] = v

versions = {}
for ver in VER_BASE:
    key = 'v' + ver.replace('.', '_')
    v = get(key)
    time.sleep(1.5)
    if v is None:
        v = (prev.get('versions') or {}).get(ver, 0)
    versions[ver] = v

installs = get('installs')
if installs is None:
    installs = prev.get('installs', 0)

data = {
    'updated': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),
    'installs': installs,
    'versions': versions,
    'days': days,
}
json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
print(json.dumps({'installs': installs, 'today': list(days.values())[-1], 'updated': data['updated']}))
