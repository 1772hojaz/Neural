import urllib.request
import sys

url = 'http://127.0.0.1:8000/'
try:
    r = urllib.request.urlopen(url, timeout=5)
    print('HTTP', r.getcode())
    data = r.read().decode('utf-8')
    print('LENGTH', len(data))
except Exception as e:
    print('ERROR', str(e))
    sys.exit(1)
