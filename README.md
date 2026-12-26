# Portfolio di Matteo Cucchiaro

Sito statico in italiano e inglese, senza dipendenze.

- `scripts/build_site.py`: testi e struttura delle pagine. Dopo una modifica: `python scripts/build_site.py`
- `scripts/art.py`: illustrazioni dei progetti
- `assets/css/site.css`: stile
- `tests/check_site.py`: controllo di link, titoli, lingue e dati personali: `python tests/check_site.py`
- `projects/`: demo e materiali dei progetti AI, con dati inventati
- `tests/test_demo.py`: prove delle demo: `python tests/test_demo.py`

Le pagine HTML in `progetti/`, `en/` e `index.html` sono generate: non modificarle a mano. Se cambia l'indirizzo del sito, aggiornare `BASE` nel generatore.
