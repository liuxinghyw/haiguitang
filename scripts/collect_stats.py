import json, os, time, datetime, urllib.request, urllib.error, base64

NS = 'haiguitang-soup'
VER_BASE = ['3.5.5', '3.5.6', '3.5.7', '3.5.8', '3.5.9']
OUT = 'stats.json'
DAYS = 14
GAP = 2.0

BASELINE_INSTALLS = 1
BASELINE_DAYS = {'2026-12-13': 1}


def ver_list():
    out = list(VER_BASE)
    try:
        with urllib.request.urlopen('https://api.github.com/repos/liuxinghyw/haiguitang/contents/update.json', timeout=12) as r:
            d = json.load(r)
            cur = json.loads(base64.b64decode(d['content']))['versionName']
            if cur not in out:
                out.append(cur)
    except Exception:
        pass
    return out


def get(key):
    url = f'https://abacus.jasoncameron.dev/get/{NS}/{key}'
    for i in range(3):
        try:
            with urllib.request.urlopen(url, timeout=12) as r:
                return int(json.load(r).get('value') or 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if e.code == 429:
                time.sleep(10)
                continue
            time.sleep(4)
        except Exception:
            time.sleep(4)
    return None


prev = {}
if os.path.exists(OUT):
    try:
        prev = json.load(open(OUT))
    except Exception:
        prev = {}

today = datetime.datetime.now(datetime.timezone.utc).date()
days = {}
for i in range(DAYS - 1, -1, -1):
    d = today - datetime.timedelta(days=i)
    k = d.isoformat()
    v = get(f'daily-{k}')
    time.sleep(GAP)
    if v is None:
        v = (prev.get('days') or {}).get(k, 0)
    days[k] = max(0, v - BASELINE_DAYS.get(k, 0))

versions = {}
for ver in ver_list():
    key = 'v' + ver.replace('.', '_')
    v = get(key)
    time.sleep(GAP)
    if v is None:
        v = (prev.get('versions') or {}).get(ver, 0)
    versions[ver] = v

installs = get('installs')
if installs is None:
    installs = prev.get('installs', 0)
else:
    installs = max(0, installs - BASELINE_INSTALLS)

data = {
    'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'installs': installs,
    'versions': versions,
    'days': days,
}
json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
print(json.dumps({'installs': installs, 'today': list(days.values())[-1], 'versions': versions, 'updated': data['updated']}))
