# RAG ibrido: dati strutturati e documenti

Demo eseguibile con dati inventati. Unisce una query SQL e una ricerca vettoriale, poi prepara il contesto con le fonti per un modello linguistico.

```
python rag_ibrido.py
python rag_ibrido.py "Quali compressori hanno la manutenzione scaduta?"
```

Richiede solo Python. Non chiama un modello linguistico: mostra il contesto che gli verrebbe passato. Per restare senza dipendenze i vettori sono conteggi di trigrammi e la scelta della query usa parole chiave; in un progetto reale servono un modello di embedding, un database vettoriale e query definite come strumenti.
