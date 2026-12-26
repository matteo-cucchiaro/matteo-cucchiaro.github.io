# Server MCP: collegare un assistente AI a un'applicazione

Demo eseguibile con dati inventati: un'applicazione di prenotazione sale esposta tramite Model Context Protocol.

- `sale_libere`: sola lettura
- `prepara_prenotazione`: crea una bozza, che una persona conferma con `python server.py --conferma ID`

Ogni chiamata viene validata e scritta in un registro. Per provarlo, configurare un client MCP con il comando `python` e il percorso assoluto di `server.py`. Richiede solo Python; l'archivio `demo.sqlite` viene creato al primo avvio.

La demo usa il trasporto locale stdio. Un server condiviso in rete richiede anche autenticazione, permessi per utente e gestione dei segreti.
