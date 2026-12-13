#!/usr/bin/env python3
"""Controllo dell'archivio auguri.json con le STESSE regole dell'app (CALENDARIO 3D 3.4.64, AuguriWeb.java) e del modulo della suite.

Uso:
  python3 controlla.py                      solo controllo: esce con 1 se c'è qualcosa da sistemare
  python3 controlla.py --ripara --oggi AAAA-MM-GG
                                            toglie i testi scartati, i doppioni e quelli uguali a uno dell'app,
                                            tiene al massimo 3000 testi (via i più vecchi), mette «aggiornato» e riscrive il file

Regole (uguali all'app):
  ev B/O/A · gruppo fra quelli dell'app · testo da 20 a 600 caratteri (spazi in fila ridotti a uno)
  {nome} obbligatorio, tranne per moglie, mamma, papa, genitori, nostro, figli, coppiaFigli
  niente link, «www.», < > \\ @ · solo {nome} {anni} {santo} {con} {nozze} e {a|b} (al massimo 40 caratteri per parte)
  {anni} {santo} {con} {nozze} solo col tag uguale · tag: anni giovane adulto grande cit santo con nozze matrimonio fid giorno:MM-GG
  mai uguale (stessa festa, stesse parole) a uno dell'app (gia_in_app.txt: solo impronte SHA-256) né a un altro dell'archivio
Avvisi (non scarta, ma vanno guardati): parole con la maiuscola a metà frase, che potrebbero essere nomi veri.
"""
import hashlib, json, os, re, sys, unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
ARCHIVIO = os.path.join(QUI, 'auguri.json')
GIA = os.path.join(QUI, 'gia_in_app.txt')
MAX_TESTI = 3000

GRUPPI = {'moglie', 'figli', 'bimbo', 'ragazzo', 'mamma', 'papa', 'fratello', 'nipote', 'genero', 'cognato', 'zio', 'cugino', 'suocero', 'famiglia',
          'amico', 'conoscente', 'tutti', 'parenti', 'nostro', 'genitori', 'coppia', 'coppiaFigli', 'coppiaFratelli', 'coppiaAmici'}
SENZA_NOME = {'moglie', 'mamma', 'papa', 'genitori', 'nostro', 'figli', 'coppiaFigli'}
TAG = re.compile(r'^(anni|giovane|adulto|grande|cit|santo|con|nozze|matrimonio|fid|giorno:(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01]))$')
DATA = re.compile(r'^20[2-9][0-9]-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$')
MF = re.compile(r'\{[^{}|]{0,40}\|[^{}|]{0,40}\}')
SEGNAPOSTO = re.compile(r'\{(nome|anni|nozze|santo|con)\}')
VIETATO = re.compile(r'(https?:|www\.|<|>|\\|@)', re.I)
# parole con la maiuscola che possono stare a metà frase senza essere nomi di persone vere (feste, Dio, autori classici citati)
AMMESSE = {'Natale', 'Pasqua', 'Capodanno', 'Epifania', 'Dio', 'Signore', 'Cielo', 'San', 'Santo', 'Santa', 'Madonna', 'Italia', 'Napoli',
           'Seneca', 'Orazio', 'Virgilio', 'Dante', 'Catullo', 'Shakespeare', 'Petrarca', 'Leopardi', 'Manzoni', 'Cicerone', 'Ovidio', 'Marco',
           'Aurelio', 'Plutarco', 'Epicuro', 'Socrate', 'Platone', 'Aristotele', 'Lucrezio', 'Goethe', 'Tolstoj', 'Dickens', 'Montaigne', 'Pascal',
           'Voltaire', 'Agostino', 'Omero', 'Esopo', 'Fedro', 'Boccaccio', 'Ariosto', 'Tasso', 'Foscolo', 'Pascoli', 'Carducci', 'Verga',
           'Collodi', 'Cervantes', 'Molière', 'Hugo', 'Victor', 'Austen', 'Wilde', 'Oscar', 'Twain', 'Mark', 'Thoreau', 'Emerson', 'Whitman',
           'Confucio', 'Buddha', 'Gibran', 'Tagore', 'Lao', 'Tzu', 'Stevenson', 'Kipling', 'Chesterton', 'Proust', 'Baudelaire', 'Rilke',
           'Commedia', 'Divina', 'Odissea', 'Iliade', 'Eneide', 'Vangelo', 'Bibbia'}


def lung(t):  # lunghezza come in Java e JavaScript (unità UTF-16)
    return len(t.encode('utf-16-le')) // 2


def chiave(ev, t):  # come auguriChiave della pagina: festa|parole senza segnaposto, accenti e punteggiatura
    s = re.sub(r'\{[^{}|]*\|[^{}|]*\}', ' ', t)
    s = re.sub(r'\{[a-z]+\}', ' ', s).lower()
    s = unicodedata.normalize('NFD', s)
    s = re.sub(r'[̀-ͯ]', '', s)
    return ev + '|' + re.sub(r'[^a-z]+', ' ', s).strip()


def voce(v):
    """(voce pulita, None) se va bene, altrimenti (None, motivo)."""
    if not isinstance(v, dict):
        return None, 'non è un oggetto'
    ev, g = v.get('ev', ''), v.get('gruppo', '')
    t = re.sub(r'\s+', ' ', str(v.get('testo', ''))).strip()
    if ev not in ('B', 'O', 'A'):
        return None, 'ev sbagliato'
    if g not in GRUPPI:
        return None, 'gruppo sconosciuto'
    if lung(t) < 20 or lung(t) > 600:
        return None, 'testo troppo corto o troppo lungo'
    if '{nome}' not in t and g not in SENZA_NOME:
        return None, 'manca {nome}'
    if VIETATO.search(t):
        return None, 'link o simboli vietati'
    resto = SEGNAPOSTO.sub('', MF.sub('', t))
    if '{' in resto or '}' in resto or '|' in resto:
        return None, 'graffe o | fuori posto'
    tags = []
    for c in str(v.get('tags', '')).split(','):
        c = c.strip()
        if not c:
            continue
        if not TAG.match(c):
            return None, 'tag sconosciuto: ' + c
        if c not in tags:
            tags.append(c)
    for k in ('anni', 'santo', 'con', 'nozze'):
        if '{' + k + '}' in t and k not in tags:
            return None, '{' + k + '} senza il tag ' + k
    d = str(v.get('data', ''))
    return {'ev': ev, 'gruppo': g, 'tags': ','.join(tags), 'testo': t, 'data': d if DATA.match(d) else ''}, None


def avvisi_nomi(t):
    """Parole con la maiuscola a metà frase che non sono nell'elenco delle ammesse."""
    out = []
    for m in re.finditer(r"[A-ZÀ-Ý][a-zà-ÿ']+", t):
        prima = t[:m.start()].rstrip(' «"“(')
        if not prima or prima[-1] in '.!?…:\n':
            continue
        w = m.group(0).split("'")[0]
        if w not in AMMESSE:
            out.append(m.group(0))
    return out


def main():
    a = sys.argv[1:]
    ripara = '--ripara' in a
    oggi = a[a.index('--oggi') + 1] if '--oggi' in a else ''
    if oggi and not DATA.match(oggi):
        sys.exit('data di --oggi sbagliata: ' + oggi)
    raw = open(ARCHIVIO, encoding='utf-8').read()
    o = json.loads(raw)
    if o.get('formato') != 1 or not isinstance(o.get('auguri'), list):
        sys.exit('archivio non nel formato 1')
    gia = set(x.strip() for x in open(GIA, encoding='utf-8') if x.strip())
    buone, scartate, avvisi, visti = [], [], [], set()
    for i, v in enumerate(o['auguri']):
        b, perche = voce(v)
        if b is None:
            scartate.append({'n': i, 'perche': perche, 'testo': str((v or {}).get('testo', ''))[:80] if isinstance(v, dict) else ''})
            continue
        k = chiave(b['ev'], b['testo'])
        h = hashlib.sha256(k.encode('utf-8')).hexdigest()
        if h in gia:
            scartate.append({'n': i, 'perche': 'uguale a uno dell’app', 'testo': b['testo'][:80]})
            continue
        if k in visti:
            scartate.append({'n': i, 'perche': 'doppione nell’archivio', 'testo': b['testo'][:80]})
            continue
        if not b['data']:
            scartate.append({'n': i, 'perche': 'manca la data (AAAA-MM-GG)', 'testo': b['testo'][:80]})
            continue
        visti.add(k)
        for w in avvisi_nomi(b['testo']):
            avvisi.append({'n': i, 'parola': w, 'testo': b['testo'][:80]})
        buone.append(b)
    tolte_vecchie = 0
    if len(buone) > MAX_TESTI:
        ordine = sorted(range(len(buone)), key=lambda j: (buone[j]['data'], j))
        via = set(ordine[:len(buone) - MAX_TESTI])
        tolte_vecchie = len(via)
        buone = [x for j, x in enumerate(buone) if j not in via]
    ris = {'testi': len(o['auguri']), 'buoni': len(buone), 'scartati': len(scartate), 'tolti_vecchi': tolte_vecchie,
           'di_oggi': sum(1 for x in buone if oggi and x['data'] == oggi), 'avvisi_nomi': len(avvisi),
           'dettaglio_scartati': scartate[:50], 'dettaglio_avvisi': avvisi[:50]}
    if ripara:
        nuovo = {'formato': 1, 'aggiornato': oggi or o.get('aggiornato', ''), 'auguri': buone}
        testo = json.dumps(nuovo, ensure_ascii=False, indent=1) + '\n'
        if len(testo.encode('utf-8')) > 1024 * 1024:
            sys.exit('archivio oltre 1 MB: l’app non lo leggerebbe')
        open(ARCHIVIO, 'w', encoding='utf-8').write(testo)
        ris['riscritto'] = True
    print(json.dumps(ris, ensure_ascii=False, indent=1))
    sys.exit(0 if ripara or (not scartate and not tolte_vecchie) else 1)


if __name__ == '__main__':
    main()
