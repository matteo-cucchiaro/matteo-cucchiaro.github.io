# Agente locale per SQL Server: materiale dimostrativo

Dati inventati per provare un agente che legge un database tramite uno strumento con parametri definiti. Non contiene un server MCP eseguibile né dati aziendali.

- `orders.json`: quattro ordini di esempio, importi in euro
- `example.sql`: query T-SQL autonoma, senza modifiche a tabelle persistenti
- `tool-contract.json`: definizione proposta dello strumento `summarize_orders`
- `evaluation.json`: domande di prova e comportamento atteso

## Indicazioni

1. Creare un utente SQL con soli permessi di lettura su una vista dedicata.
2. Validare le date nel server e passarle come parametri, mai concatenate nel testo SQL.
3. Limitare righe, durata e intervallo massimo della query.
4. Confrontare ogni risposta con i risultati attesi in `evaluation.json`.
