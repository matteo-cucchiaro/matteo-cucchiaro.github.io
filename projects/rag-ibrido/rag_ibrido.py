"""RAG ibrido dimostrativo: ricerca vettoriale sui testi e SQL sui dati strutturati.

Solo libreria standard, dati inventati. Uso: python rag_ibrido.py ["domanda"]
I vettori sono semplici conteggi di trigrammi: servono a mostrare il meccanismo.
In un progetto reale li produce un modello di embedding e li conserva un database vettoriale.
"""
import math
import re
import sqlite3
import sys
from collections import Counter

OGGI = '2026-12-01'
IMPIANTI = [('P-01', 'pompa', 'Linea A', '2026-09-15'), ('P-02', 'pompa', 'Linea B', '2027-02-10'),
            ('P-03', 'pompa', 'Linea C', '2026-11-20'), ('C-01', 'compressore', 'Linea A', '2026-10-05')]
PASSAGGI = [
    ('MAN-01', 'pompa', 'Manutenzione scaduta di una pompa: fermare la macchina, controllare le guarnizioni e registrare l’esito prima del riavvio.'),
    ('MAN-02', 'compressore', 'Manutenzione scaduta di un compressore: scaricare la pressione, sostituire il filtro e verificare la valvola di sicurezza.'),
    ('MAN-03', 'pompa', 'Avviamento ordinario di una pompa: aprire la valvola di aspirazione e controllare il senso di rotazione.'),
    ('AMM-01', None, 'Le richieste di ferie si inviano al responsabile almeno dieci giorni prima.')]


def vettore(testo):
    pulito = ' '.join(re.findall(r'\w+', testo.lower()))
    return Counter(pulito[i:i + 3] for i in range(len(pulito) - 2))


def somiglianza(a, b):
    prodotto = sum(n * b[k] for k, n in a.items())
    return prodotto / (math.sqrt(sum(n * n for n in a.values())) * math.sqrt(sum(n * n for n in b.values())) or 1)


def prepara():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE impianti (codice TEXT PRIMARY KEY, tipo TEXT, linea TEXT, scadenza TEXT)')
    db.executemany('INSERT INTO impianti VALUES (?, ?, ?, ?)', IMPIANTI)
    return db, [(codice, tipo, testo, vettore(testo)) for codice, tipo, testo in PASSAGGI]


def cerca(domanda, db, indice, soglia=0.2):
    """Restituisce i fatti dal database relazionale e i passaggi dall'indice vettoriale."""
    parole = domanda.lower()
    tipo = 'pompa' if 'pomp' in parole else 'compressore' if 'compressor' in parole else None
    righe = []
    if tipo and 'scadut' in parole:
        righe = db.execute('SELECT codice, linea, scadenza FROM impianti WHERE tipo = ? AND scadenza < ? ORDER BY scadenza', (tipo, OGGI)).fetchall()
    q = vettore(domanda)
    # Il dato strutturato restringe la ricerca: un manuale per compressori non risponde su una pompa.
    candidati = [(somiglianza(q, v), codice, testo) for codice, t, testo, v in indice if tipo is None or t == tipo]
    trovati = sorted((c for c in candidati if c[0] >= soglia), reverse=True)[:1]
    return righe, trovati


def contesto(domanda, db, indice):
    """Testo da passare al modello linguistico: fatti, passaggi e fonti restano distinti."""
    righe, trovati = cerca(domanda, db, indice)
    if not righe and not trovati:
        return 'Informazione non presente nelle fonti.'
    fatti = [f'- {c}, {linea}, scadenza {s} [impianti]' for c, linea, s in righe]
    testi = [f'- {t} [{c}]' for _, c, t in trovati]
    return '\n'.join(['Dati:', *(fatti or ['- nessuno']), 'Documenti:', *(testi or ['- nessuno'])])


if __name__ == '__main__':
    print(contesto(' '.join(sys.argv[1:]) or 'Quali pompe hanno la manutenzione scaduta e che cosa devo fare?', *prepara()))
