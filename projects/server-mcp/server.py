"""Server MCP dimostrativo: collega un assistente AI a un'applicazione di prenotazione sale.

Solo libreria standard, dati inventati, trasporto stdio (un messaggio JSON per riga).
Uso come server MCP: python server.py
Conferma di una bozza, riservata a una persona: python server.py --conferma 1
"""
import json
import re
import sqlite3
import sys
from datetime import date
from pathlib import Path

ARCHIVIO = Path(__file__).with_name('demo.sqlite')
VERSIONI = ('2025-06-18', '2025-03-26', '2024-11-05')
SCHEMA = {'type': 'object', 'additionalProperties': False}
GIORNO = {'type': 'string', 'description': 'Data nel formato AAAA-MM-GG'}
STRUMENTI = [
    {'name': 'sale_libere', 'description': 'Elenca le sale senza prenotazioni confermate in una data. Sola lettura.',
     'inputSchema': {**SCHEMA, 'properties': {'giorno': GIORNO, 'posti': {'type': 'integer', 'minimum': 1}}, 'required': ['giorno', 'posti']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'prepara_prenotazione', 'description': 'Prepara una bozza. Non prenota: una persona deve confermarla fuori dalla conversazione.',
     'inputSchema': {**SCHEMA, 'properties': {'sala': {'type': 'string'}, 'giorno': GIORNO}, 'required': ['sala', 'giorno']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False}},
]


def apri(percorso=ARCHIVIO):
    db = sqlite3.connect(percorso)
    db.executescript('''CREATE TABLE IF NOT EXISTS sale (nome TEXT PRIMARY KEY, posti INTEGER);
        CREATE TABLE IF NOT EXISTS prenotazioni (id INTEGER PRIMARY KEY, sala TEXT, giorno TEXT, stato TEXT);
        CREATE UNIQUE INDEX IF NOT EXISTS una_conferma ON prenotazioni (sala, giorno) WHERE stato = 'confermata';
        CREATE TABLE IF NOT EXISTS registro (id INTEGER PRIMARY KEY, quando TEXT DEFAULT CURRENT_TIMESTAMP, strumento TEXT, parametri TEXT, esito TEXT);''')
    db.executemany('INSERT OR IGNORE INTO sale VALUES (?, ?)', [('Betulla', 6), ('Quercia', 12), ('Tiglio', 20)])
    db.commit()
    return db


def giorno_valido(valore):
    if not isinstance(valore, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', valore):
        raise ValueError('La data deve essere nel formato AAAA-MM-GG.')
    date.fromisoformat(valore)
    return valore


def libere(db, giorno, posti):
    return [{'sala': n, 'posti': p} for n, p in db.execute(
        "SELECT nome, posti FROM sale WHERE posti >= ? AND nome NOT IN (SELECT sala FROM prenotazioni WHERE giorno = ? AND stato = 'confermata') ORDER BY posti", (posti, giorno))]


def esegui(db, nome, p):
    schema = next((s['inputSchema'] for s in STRUMENTI if s['name'] == nome), None)
    if schema is None:
        raise ValueError('Strumento non disponibile.')
    if not isinstance(p, dict) or set(p) != set(schema['required']):
        raise ValueError('Parametri richiesti: ' + ', '.join(schema['required']) + '.')
    giorno = giorno_valido(p['giorno'])
    if nome == 'sale_libere':
        if type(p['posti']) is not int or p['posti'] < 1:
            raise ValueError('I posti devono essere un numero intero positivo.')
        return {'sale': libere(db, giorno, p['posti'])}
    if p['sala'] not in [s['sala'] for s in libere(db, giorno, 1)]:
        raise ValueError('Sala inesistente o già prenotata in quella data.')
    riga = db.execute("INSERT INTO prenotazioni (sala, giorno, stato) VALUES (?, ?, 'da confermare')", (p['sala'], giorno))
    return {'bozza': riga.lastrowid, 'sala': p['sala'], 'giorno': giorno, 'stato': 'da confermare'}


def chiama(db, nome, parametri):
    try:
        dati, errore = esegui(db, nome, parametri), False
    except ValueError as e:
        dati, errore = {'errore': str(e)}, True
    db.execute('INSERT INTO registro (strumento, parametri, esito) VALUES (?, ?, ?)', (str(nome), json.dumps(parametri), 'errore' if errore else 'ok'))
    db.commit()
    return {'content': [{'type': 'text', 'text': json.dumps(dati, ensure_ascii=False)}], 'structuredContent': dati, 'isError': errore}


def rispondi(db, messaggio):
    if not isinstance(messaggio, dict) or 'method' not in messaggio:
        return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Richiesta non valida'}}
    if 'id' not in messaggio:
        return None
    metodo, p = messaggio['method'], messaggio.get('params') or {}
    risposta = {'jsonrpc': '2.0', 'id': messaggio['id']}
    if metodo == 'initialize':
        versione = p.get('protocolVersion')
        risposta['result'] = {'protocolVersion': versione if versione in VERSIONI else VERSIONI[0], 'capabilities': {'tools': {}},
                              'serverInfo': {'name': 'prenotazioni-demo', 'version': '1.0.0'}}
    elif metodo == 'ping':
        risposta['result'] = {}
    elif metodo == 'tools/list':
        risposta['result'] = {'tools': STRUMENTI}
    elif metodo == 'tools/call':
        risposta['result'] = chiama(db, p.get('name'), p.get('arguments', {}))
    else:
        risposta['error'] = {'code': -32601, 'message': 'Metodo non disponibile'}
    return risposta


def conferma(db, numero):
    try:
        fatto = db.execute("UPDATE prenotazioni SET stato = 'confermata' WHERE id = ? AND stato = 'da confermare'", (numero,)).rowcount
        db.commit()
    except sqlite3.IntegrityError:
        return 'La sala è già stata prenotata per quella data.'
    return 'Prenotazione confermata.' if fatto else 'Bozza non trovata.'


if __name__ == '__main__':
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    archivio = apri()
    if len(sys.argv) == 3 and sys.argv[1] == '--conferma':
        print(conferma(archivio, sys.argv[2]))
    else:
        for riga in sys.stdin:
            if riga.strip():
                try:
                    esito = rispondi(archivio, json.loads(riga))
                except json.JSONDecodeError:
                    esito = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'JSON non valido'}}
                if esito is not None:
                    print(json.dumps(esito, ensure_ascii=False), flush=True)
