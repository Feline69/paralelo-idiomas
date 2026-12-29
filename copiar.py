# Copia los idiomas que usa Paralelo desde ORIGEN, comprueba cada archivo (tamaño y SHA-256) y los sube por partes.
import hashlib, json, os, subprocess, time, urllib.request
ORIGEN = 'https://huggingface.co/seungduk/bergamot-translation-models/resolve/04f683efab044e5679099c73099dbef92e778dde/'
TIPOS = {'model', 'lex', 'vocab', 'srcvocab', 'trgvocab'}
SALIDAS = {'en-es', 'en-pt', 'en-fr'}
PARTE = 300_000_000

def baja(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r: return r.read()
        except Exception as e:
            if i == 4: raise
            print('reintento', e, flush=True); time.sleep(5 * (i + 1))

def git(*a): subprocess.run(['git', *a], check=True)
def sube(msg):
    git('add', '-A')
    if subprocess.run(['git', 'diff', '--cached', '--quiet']).returncode:
        git('commit', '-qm', msg); git('push', '-q', 'origin', 'HEAD:main')

def bien(f, b): return len(b) == f['bytes'] and hashlib.sha256(b).hexdigest() == f['sha256']

m = json.loads(baja(ORIGEN + 'manifest.json'))
m['files'] = [f for f in m['files'] if f['kind'] in TIPOS and (f['direction'].endswith('-en') or f['direction'] in SALIDAS)]
n = 0
for f in m['files']:
    p = f['location']
    assert not p.startswith('/') and '..' not in p
    if os.path.exists(p) and bien(f, open(p, 'rb').read()): continue
    b = baja(ORIGEN + p)
    if not bien(f, b): raise SystemExit('archivo distinto: ' + p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(b); n += len(b)
    if n > PARTE: sube('Idiomas'); n = 0
# El manifiesto va al final: si existe, está todo.
json.dump(m, open('manifest.json', 'w'), separators=(',', ':'))
sube('Idiomas completos')
print(len(m['files']), 'archivos', sum(f['bytes'] for f in m['files']), 'bytes')
