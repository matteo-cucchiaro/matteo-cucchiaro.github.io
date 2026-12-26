"""Genera il sito statico in italiano e inglese. Uso, dalla root: python scripts/build_site.py

Testi e struttura stanno in questo file; le illustrazioni in scripts/art.py, lo stile in assets/css/site.css.
Se cambia l'indirizzo pubblico basta aggiornare BASE.
"""
import re
from html import escape
from pathlib import Path

import art

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://matteo-cucchiaro.github.io/'
EMAIL = 'matteocucchiaro1998@gmail.com'
LINKEDIN = 'https://www.linkedin.com/in/matteo-cucchiaro-416586285/'
GITHUB = 'https://github.com/matteo-cucchiaro'
CHESS = GITHUB + '/chess-tournament-db'
KITS = GITHUB + '/matteo-cucchiaro.github.io/tree/main/projects/'

UI = {
    'it': dict(skip='Vai al contenuto', projects='Progetti AI', data='Dati', approach='Approccio', skills='Competenze', about='Profilo', contact='Contatti',
               other='English', other_lang='en', back='Tutti i progetti', next='Prossimo progetto', read='Leggi il progetto',
               tools='Strumenti', nav='Navigazione principale', foot='IT Business Analyst · Gemona del Friuli (UD)'),
    'en': dict(skip='Skip to content', projects='AI projects', data='Data', approach='Approach', skills='Skills', about='Background', contact='Contact',
               other='Italiano', other_lang='it', back='All projects', next='Next project', read='Read the project',
               tools='Tools', nav='Main navigation', foot='IT Business Analyst · Gemona del Friuli, Italy'),
}


def flow(items):
    return '<ol class="flow">' + ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in items) + '</ol>'


def table(caption, head, rows):
    return ('<div class="scroll"><table><caption>' + caption + '</caption><thead><tr>' + ''.join(f'<th scope="col">{h}</th>' for h in head)
            + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + re.sub(r'\b[A-Z]+-\d+\b', r'<span class="code">\g<0></span>', c) + '</td>' for c in row) + '</tr>' for row in rows) + '</tbody></table></div>')


def code(text):
    return '<pre><code>' + escape(text.strip('\n')) + '</code></pre>'


# Quota di voli cancellati per mese, calcolata su flights.csv (cancellati / programmati).
CANCELLED = [2.55, 4.78, 2.18, 0.93, 1.15, 1.81, 0.92, 0.99, 0.45, 0.50, 0.98, 1.68]


def bars(caption, head, months, lang):
    rows = ''
    for month, value in zip(months, CANCELLED):
        label = f'{value:.2f}%'.replace('.', ',') if lang == 'it' else f'{value:.2f}%'
        peak = ' class="peak"' if value == max(CANCELLED) else ''
        rows += f'<tr{peak}><th scope="row">{month}</th><td><i style="width:{value / max(CANCELLED) * 100:.1f}%"></i></td><td>{label}</td></tr>'
    return (f'<table class="bars"><caption>{caption}</caption><thead><tr><th scope="col">{head[0]}</th><td></td>'
            f'<th scope="col">{head[1]}</th></tr></thead><tbody>{rows}</tbody></table>')


TRIGGER = '''
CREATE TRIGGER trg_Storico_Risultati ON Matches AFTER UPDATE AS
BEGIN
    INSERT INTO Log_Modifiche_Risultati
        (Tournament_ID, Round_Number, Board_Number, Vecchio_Risultato, Nuovo_Risultato)
    SELECT i.Tournament_ID, i.Round_Number, i.Board_Number, d.Result, i.Result
    FROM inserted AS i
    JOIN deleted AS d
      ON i.Tournament_ID = d.Tournament_ID
     AND i.Round_Number = d.Round_Number
     AND i.Board_Number = d.Board_Number
    WHERE i.Result <> d.Result
       OR (d.Result IS NULL AND i.Result IS NOT NULL);
END
'''
QUERY = '''
SELECT TOP (20) Region, SUM(Amount) AS TotalAmount
FROM portfolio_demo.Orders
WHERE OrderDate >= @start AND OrderDate < @end
GROUP BY Region
ORDER BY TotalAmount DESC, Region;
'''

# Ogni progetto: slug per lingua, strumenti, elemento visivo e testi.
CASES = [
    dict(
        slug=('rag-ibrido', 'hybrid-rag'), tools='RAG ibrido · Database vettoriale · SQL · Python',
        tools_en='Hybrid RAG · Vector database · SQL · Python',
        it=dict(
            title='RAG ibrido: documenti e dati nella stessa risposta',
            card='Un database vettoriale trova i testi pertinenti, uno relazionale fornisce i dati esatti. Il modello riceve entrambi, con le fonti.',
            lead='Un’architettura che unisce ricerca per significato e query SQL, per domande a cui un solo archivio non sa rispondere.',
            body=lambda: '''<h2>Il problema</h2><p>“Quali pompe hanno la manutenzione scaduta e che cosa devo fare?” contiene due domande. La prima richiede un elenco esatto, la seconda una procedura scritta. La ricerca vettoriale trova testi simili ma non sa filtrare con certezza una data; SQL filtra le date ma non interpreta un manuale.</p>
<h2>Come funziona</h2>''' + flow([('1. Domanda', 'Il sistema riconosce quali dati e quali documenti servono'), ('2. Database relazionale', 'Una query con parametri restituisce codici, date e stati esatti'), ('3. Database vettoriale', 'La ricerca per significato recupera i passaggi, filtrati con i dati già trovati'), ('4. Contesto', 'Fatti e testi arrivano al modello separati, ognuno con la sua fonte'), ('5. Risposta', 'Il modello collega le informazioni e cita da dove vengono')])
            + '''<h2>Un esempio</h2><p class="note">Risultato della demo su GitHub, con impianti e procedure inventati. La demo si ferma al contesto da passare al modello.</p>'''
            + table('Che cosa arriva al modello', ['Origine', 'Informazione', 'Fonte'], [['SQL', 'P-01, Linea A, scadenza 15 settembre 2026', 'impianti'], ['SQL', 'P-03, Linea C, scadenza 20 novembre 2026', 'impianti'], ['Vettoriale', 'Fermare la macchina, controllare le guarnizioni e registrare l’esito prima del riavvio.', 'MAN-01']])
            + '''<h2>Scelte tecniche</h2><ul><li><strong>Ogni archivio fa il suo mestiere.</strong> Numeri, date e stati vengono sempre da SQL, mai dalla memoria del modello.</li><li><strong>I dati guidano la ricerca.</strong> Se la domanda riguarda una pompa, i manuali dei compressori sono esclusi prima del confronto.</li><li><strong>Soglia minima.</strong> Se nessun passaggio è abbastanza vicino, il sistema dichiara che l’informazione manca.</li><li><strong>Permessi a monte.</strong> I filtri di accesso vanno applicati durante la ricerca, non affidati alle istruzioni del modello.</li></ul>
<h2>Limiti</h2><p>Due archivi vanno tenuti allineati: un documento aggiornato e un dato vecchio producono una risposta incoerente. La demo usa vettori semplificati per funzionare senza installazioni; un sistema reale richiede un modello di embedding e prove su domande vere.</p>
<p><a class="button" href="''' + KITS + '''rag-ibrido">Codice su GitHub</a></p>'''),
        en=dict(
            title='Hybrid RAG: documents and data in one answer',
            card='A vector database finds the relevant text, a relational one supplies exact data. The model gets both, with sources.',
            lead='An architecture that combines search by meaning with SQL queries, for questions a single store cannot answer.',
            body=lambda: '''<h2>The problem</h2><p>“Which pumps are overdue for maintenance, and what should I do?” is two questions. The first needs an exact list, the second a written procedure. Vector search finds similar text but cannot reliably filter by date; SQL filters dates but cannot interpret a manual.</p>
<h2>How it works</h2>''' + flow([('1. Question', 'The system works out which data and documents are needed'), ('2. Relational database', 'A parameterised query returns exact codes, dates and statuses'), ('3. Vector database', 'Search by meaning retrieves passages, filtered using the data already found'), ('4. Context', 'Facts and text reach the model separately, each with its source'), ('5. Answer', 'The model connects the information and cites where it came from')])
            + '''<h2>An example</h2><p class="note">Output of the GitHub demo, translated, with invented equipment and procedures. The demo stops at the context passed to the model.</p>'''
            + table('What the model receives', ['Origin', 'Information', 'Source'], [['SQL', 'P-01, Line A, due 15 September 2026', 'equipment'], ['SQL', 'P-03, Line C, due 20 November 2026', 'equipment'], ['Vector', 'Stop the machine, check the seals and record the outcome before restarting.', 'MAN-01']])
            + '''<h2>Technical choices</h2><ul><li><strong>Each store does its own job.</strong> Numbers, dates and statuses always come from SQL, never from the model’s memory.</li><li><strong>Data guides the search.</strong> If the question is about a pump, compressor manuals are excluded before the comparison.</li><li><strong>Minimum threshold.</strong> If no passage is close enough, the system says the information is missing.</li><li><strong>Permissions come first.</strong> Access filters belong in the search itself, not in the model’s instructions.</li></ul>
<h2>Limits</h2><p>Two stores have to stay in step: an updated document and stale data produce an inconsistent answer. The demo uses simplified vectors so it runs without installing anything; a real system needs an embedding model and testing on real questions.</p>
<p><a class="button" href="''' + KITS + '''rag-ibrido">Code on GitHub (Italian)</a></p>''')),
    dict(
        slug=('server-mcp', 'mcp-server'), tools='MCP · Python · SQL · Agenti AI', tools_en='MCP · Python · SQL · AI agents',
        it=dict(
            title='Collegare l’AI agli applicativi con MCP',
            card='Un connettore che permette a un assistente AI di leggere dati e preparare operazioni, lasciando la conferma a una persona.',
            lead='Applicazioni che fanno da ponte tra un modello linguistico e i software già in uso, con operazioni definite e controllabili.',
            body=lambda: '''<h2>Il problema</h2><p>Un assistente AI che non accede agli applicativi può solo dare consigli. Dargli accesso libero, però, è rischioso. Serve uno strato intermedio che decida che cosa può vedere, che cosa può fare e chi conferma.</p>
<h2>Che cos’è MCP</h2><p>Il Model Context Protocol è uno standard aperto per collegare i modelli a dati e strumenti. Un connettore scritto una volta può servire più assistenti compatibili, senza un’integrazione diversa per ciascuno.</p>
<h2>Come funziona</h2>''' + flow([('1. Richiesta', 'L’utente chiede una sala per dodici persone'), ('2. Scelta dello strumento', 'Il modello sceglie tra le operazioni pubblicate dal server'), ('3. Controllo', 'Il server verifica nome, parametri e formato prima di toccare i dati'), ('4. Bozza', 'L’operazione viene preparata, ma non eseguita'), ('5. Conferma', 'Una persona approva fuori dalla conversazione con il modello')])
            + '''<h2>Un esempio</h2><p class="note">La demo su GitHub è un server MCP funzionante per un’applicazione inventata di prenotazione sale. Non riproduce sistemi aziendali.</p>'''
            + table('Che cosa può fare l’assistente', ['Operazione', 'Accesso', 'Chi decide'], [['Cercare sale libere', 'Sola lettura', 'Assistente'], ['Preparare una prenotazione', 'Crea una bozza', 'Assistente'], ['Confermare', 'Scrittura', 'Persona'], ['Altre operazioni', 'Non disponibili', 'Nessuno']])
            + '''<h2>Scelte tecniche</h2><ul><li><strong>Poche operazioni, ben descritte.</strong> Il modello non riceve accesso al database né può scrivere SQL.</li><li><strong>La conferma non è uno strumento.</strong> Il modello non può approvare da solo ciò che ha preparato.</li><li><strong>Registro delle chiamate.</strong> Strumento, parametri ed esito restano salvati, compresi i tentativi rifiutati.</li><li><strong>Regole nel server.</strong> Una doppia prenotazione è bloccata dal database, qualunque cosa chieda il modello.</li></ul>
<h2>Limiti</h2><p>La demo funziona in locale per un solo utente. Un connettore condiviso richiede autenticazione, permessi per persona, gestione delle credenziali e protezione dalle istruzioni nascoste nei contenuti letti dal modello.</p>
<p><a class="button" href="''' + KITS + '''server-mcp">Codice su GitHub</a></p>'''),
        en=dict(
            title='Connecting AI to applications with MCP',
            card='A connector that lets an AI assistant read data and prepare operations, while a person keeps the final say.',
            lead='Applications that bridge a language model and existing software, through defined operations that can be checked.',
            body=lambda: '''<h2>The problem</h2><p>An AI assistant with no access to applications can only give advice. Giving it free access, however, is risky. What is needed is a layer in between that decides what it can see, what it can do and who confirms.</p>
<h2>What MCP is</h2><p>The Model Context Protocol is an open standard for connecting models to data and tools. A connector written once can serve several compatible assistants, without a separate integration for each.</p>
<h2>How it works</h2>''' + flow([('1. Request', 'The user asks for a room for twelve people'), ('2. Tool choice', 'The model picks from the operations published by the server'), ('3. Check', 'The server verifies name, parameters and format before touching any data'), ('4. Draft', 'The operation is prepared but not carried out'), ('5. Confirmation', 'A person approves it outside the conversation with the model')])
            + '''<h2>An example</h2><p class="note">The GitHub demo is a working MCP server for an invented room booking application. It does not reproduce any company system.</p>'''
            + table('What the assistant can do', ['Operation', 'Access', 'Who decides'], [['Find free rooms', 'Read only', 'Assistant'], ['Prepare a booking', 'Creates a draft', 'Assistant'], ['Confirm', 'Write', 'Person'], ['Anything else', 'Not available', 'Nobody']])
            + '''<h2>Technical choices</h2><ul><li><strong>Few operations, well described.</strong> The model gets no database access and cannot write SQL.</li><li><strong>Confirmation is not a tool.</strong> The model cannot approve what it has prepared.</li><li><strong>Call log.</strong> Tool, parameters and outcome are stored, including rejected attempts.</li><li><strong>Rules live in the server.</strong> The database blocks a double booking whatever the model asks for.</li></ul>
<h2>Limits</h2><p>The demo runs locally for a single user. A shared connector needs authentication, per-person permissions, credential management and protection against instructions hidden in the content the model reads.</p>
<p><a class="button" href="''' + KITS + '''server-mcp">Code on GitHub (Italian)</a></p>''')),
    dict(
        slug=('sql-agent', 'sql-agent'), tools='SQL Server · Qwen Code · Ollama · MCP',
        it=dict(
            title='Un agente AI locale per interrogare SQL Server',
            card='Una domanda in italiano diventa una lettura controllata del database, con un modello che gira in locale.',
            lead='Ho collegato un modello linguistico locale a SQL Server, in modo che possa leggere i dati attraverso strumenti definiti.',
            body=lambda: '''<h2>Il problema</h2><p>Chi ha bisogno di un dato spesso deve aspettare che qualcuno scriva la query. Un modello linguistico può accorciare il percorso, a patto che il risultato si possa controllare e che il modello non possa modificare nulla.</p>
<h2>Che cosa ho fatto</h2><p>Ho realizzato il collegamento tra Qwen Code, che gestisce la conversazione e gli strumenti, un modello eseguito in locale con Ollama e SQL Server, raggiunto tramite un server MCP.</p>''' + flow([('Qwen Code', 'Riceve la domanda e gestisce le chiamate agli strumenti'), ('Ollama', 'Esegue il modello sul computer locale'), ('Server MCP', 'Espone al modello solo le operazioni previste'), ('SQL Server', 'Applica i permessi ed esegue la query')])
            + '''<h2>Un esempio</h2><p class="note">Esempio illustrativo con quattro ordini inventati. Gli stessi dati sono nel materiale su GitHub.</p><p><strong>Domanda:</strong> qual è il valore degli ordini per area a gennaio 2026?</p>''' + code(QUERY)
            + table('Risultato, periodo dal 1° gennaio al 1° febbraio 2026 escluso', ['Area', 'Valore ordini'], [['Nord', '1.200 €'], ['Sud', '800 €']])
            + '''<h2>Scelte tecniche</h2><ul><li><strong>Sola lettura garantita dal database.</strong> Il divieto di modificare i dati sta nei permessi dell’utente SQL, non nelle istruzioni al modello.</li><li><strong>Strumenti delimitati.</strong> Meglio una funzione con parametri precisi che una query libera: riduce gli errori e si controlla facilmente.</li><li><strong>Risposta con la query.</strong> Periodo, unità di misura e SQL accompagnano sempre il numero.</li><li><strong>Domande ambigue.</strong> “Come vanno le vendite?” richiede una precisazione, non una query a caso.</li></ul>
<h2>Limiti</h2><p>Un modello locale tiene l’elaborazione sul proprio computer, ma richiede risorse adeguate e può sbagliare parametri. Per questo il risultato va sempre confrontato con query di riferimento.</p>
<p><a class="button" href="''' + KITS + '''sql-agent">Materiale dimostrativo su GitHub</a></p>'''),
        en=dict(
            title='A local AI agent for querying SQL Server',
            card='A plain-language question becomes a controlled database read, using a model that runs locally.',
            lead='I connected a local language model to SQL Server so it can read data through clearly defined tools.',
            body=lambda: '''<h2>The problem</h2><p>People who need a figure often have to wait for someone to write the query. A language model can shorten that path, provided the result can be checked and the model cannot change anything.</p>
<h2>What I did</h2><p>I built the connection between Qwen Code, which manages the conversation and the tools, a model running locally on Ollama, and SQL Server, reached through an MCP server.</p>''' + flow([('Qwen Code', 'Receives the question and manages tool calls'), ('Ollama', 'Runs the model on the local machine'), ('MCP server', 'Exposes only the intended operations to the model'), ('SQL Server', 'Enforces permissions and runs the query')])
            + '''<h2>An example</h2><p class="note">Illustrative example with four invented orders. The same data is in the GitHub material.</p><p><strong>Question:</strong> what is the order value by region in January 2026?</p>''' + code(QUERY)
            + table('Result, from 1 January to 1 February 2026 (excluded)', ['Region', 'Order value'], [['Nord (North)', '€1,200'], ['Sud (South)', '€800']])
            + '''<h2>Technical choices</h2><ul><li><strong>Read-only enforced by the database.</strong> The ban on changes sits in the SQL user’s permissions, not in the model’s instructions.</li><li><strong>Narrow tools.</strong> A function with precise parameters beats a free-form query: fewer errors, easier to check.</li><li><strong>The query comes with the answer.</strong> Period, unit and SQL always accompany the figure.</li><li><strong>Ambiguous questions.</strong> “How are sales going?” calls for clarification, not a guessed query.</li></ul>
<h2>Limits</h2><p>A local model keeps processing on your own machine, but it needs adequate resources and can get parameters wrong. Results should always be compared with reference queries.</p>
<p><a class="button" href="''' + KITS + '''sql-agent">Demo material on GitHub (Italian)</a></p>''')),
    dict(
        slug=('rag-anythingllm', 'rag-anythingllm'), tools='AnythingLLM · RAG · LLM',
        it=dict(
            title='Consultare procedure con il RAG',
            card='Domande in linguaggio naturale su un insieme di documenti, con la fonte accanto a ogni risposta.',
            lead='Ho usato AnythingLLM per rendere interrogabile una raccolta di documenti, mantenendo il legame con la fonte.',
            body=lambda: '''<h2>Il problema</h2><p>Per rispondere a una domanda operativa può servire leggere più procedure. Una risposta è utile solo se si capisce da quale documento viene e se il sistema ammette quando l’informazione manca.</p>
<h2>Che cosa ho fatto</h2><p>Ho usato AnythingLLM per applicare il RAG, cioè la ricerca nei documenti prima della generazione della risposta, alla consultazione di una raccolta di procedure.</p>''' + flow([('1. Preparazione', 'Documenti con titolo, versione e responsabile'), ('2. Indicizzazione', 'Il testo è diviso in passaggi e trasformato in vettori'), ('3. Recupero', 'La domanda trova i passaggi più pertinenti'), ('4. Risposta', 'Il modello usa solo quei passaggi e cita la fonte')])
            + '''<h2>Un esempio</h2><p class="note">Esempio illustrativo: procedure e risposte sono inventate. Nessun documento aziendale è pubblicato.</p>'''
            + table('Tre domande tipiche', ['Domanda', 'Risposta attesa', 'Fonte'], [['Entro quanto ricevo risposta a un ticket critico?', 'Entro 4 ore lavorative. Il tempo di risoluzione dipende dalla diagnosi.', 'DOC-01'], ['Chi approva un accesso?', 'Il titolare del sistema, su richiesta del responsabile di funzione.', 'DOC-02'], ['Qual è la retribuzione del responsabile IT?', 'L’informazione non è presente nei documenti.', 'Nessuna']])
            + '''<h2>Scelte tecniche</h2><ul><li><strong>Una versione valida per documento.</strong> Le revisioni superate escono dall’indice, altrimenti il sistema può citare regole vecchie.</li><li><strong>Meglio non rispondere che inventare.</strong> Le domande senza risposta fanno parte delle prove, al pari di quelle normali.</li><li><strong>Accessi separati.</strong> Ogni area consulta solo i documenti che è autorizzata a vedere.</li></ul>
<h2>Come lo valuto</h2><p>Controllo separatamente due aspetti: se il passaggio giusto è stato recuperato e se la risposta è fedele a quel passaggio. Così si capisce se intervenire sulla ricerca o sulle istruzioni al modello.</p>
<p><a class="button" href="''' + KITS + '''rag-anythingllm">Materiale dimostrativo su GitHub</a></p>'''),
        en=dict(
            title='Searching procedures with RAG',
            card='Plain-language questions over a set of documents, with the source next to every answer.',
            lead='I used AnythingLLM to make a document collection searchable while keeping the link to the source.',
            body=lambda: '''<h2>The problem</h2><p>Answering an operational question can mean reading several procedures. An answer is only useful if you can see which document it comes from, and if the system admits when the information is missing.</p>
<h2>What I did</h2><p>I used AnythingLLM to apply RAG, which searches the documents before generating an answer, to a collection of procedures.</p>''' + flow([('1. Preparation', 'Documents with title, version and owner'), ('2. Indexing', 'Text is split into passages and turned into vectors'), ('3. Retrieval', 'The question finds the most relevant passages'), ('4. Answer', 'The model uses only those passages and cites the source')])
            + '''<h2>An example</h2><p class="note">Illustrative example: procedures and answers are invented. No company documents are published.</p>'''
            + table('Three typical questions', ['Question', 'Expected answer', 'Source'], [['How soon do I get a reply to a critical ticket?', 'Within 4 working hours. Resolution time depends on the diagnosis.', 'DOC-01'], ['Who approves system access?', 'The system owner, at the request of the department head.', 'DOC-02'], ['What is the IT manager’s salary?', 'The documents do not contain this information.', 'None']])
            + '''<h2>Technical choices</h2><ul><li><strong>One valid version per document.</strong> Superseded revisions leave the index, otherwise the system may cite old rules.</li><li><strong>No answer is better than an invented one.</strong> Unanswerable questions are part of testing, just like normal ones.</li><li><strong>Separate access.</strong> Each department can only search the documents it is allowed to see.</li></ul>
<h2>How I evaluate it</h2><p>I check two things separately: whether the right passage was retrieved, and whether the answer is faithful to it. That shows whether to work on the search or on the model’s instructions.</p>
<p><a class="button" href="''' + KITS + '''rag-anythingllm">Demo material on GitHub (Italian)</a></p>''')),
    dict(
        slug=('ticket-power-automate', 'power-automate-tickets'), tools='Power Automate · SharePoint · Teams',
        it=dict(
            title='Ticket IT automatizzati con Power Automate',
            card='Una richiesta arriva, viene registrata, assegnata e seguita fino alla chiusura senza passaggi manuali via email.',
            lead='Un flusso per raccogliere le richieste interne in un solo posto, assegnarle e avvisare le persone giuste.',
            body=lambda: '''<p class="note">Progetto dimostrativo: processo generico e dati inventati.</p>
<h2>Il problema</h2><p>Quando le richieste arrivano per email, telefono e chat, è difficile sapere quante sono, chi le segue e quali sono ferme. Serve un unico registro, aggiornato senza chiedere alle persone di compilare due volte le stesse informazioni.</p>
<h2>Come funziona</h2>''' + flow([('1. Raccolta', 'Un modulo chiede categoria, priorità e descrizione. I campi obbligatori evitano richieste incomplete.'), ('2. Registrazione', 'Power Automate crea l’elemento nella lista SharePoint con stato “Nuovo” e data di apertura.'), ('3. Assegnazione', 'Una tabella di abbinamento collega ogni categoria a un referente: per cambiarlo non si modifica il flusso.'), ('4. Notifica', 'Teams avvisa il referente. Il richiedente riceve conferma e, alla chiusura, l’esito.'), ('5. Controllo', 'Ogni mattina un flusso pianificato elenca i ticket aperti oltre la soglia prevista.')])
            + table('Esempio di registro, dati inventati', ['Ticket', 'Categoria', 'Priorità', 'Stato', 'Aperto da'], [['T-0142', 'Gestionale', 'Alta', 'In lavorazione', '3 ore'], ['T-0143', 'Accessi', 'Media', 'Nuovo', '1 ora'], ['T-0139', 'Stampanti', 'Bassa', 'In attesa del richiedente', '2 giorni'], ['T-0137', 'Report', 'Media', 'Chiuso', '1 giorno']])
            + '''<h2>Scelte tecniche</h2><ul><li><strong>Regole nei dati, non nel flusso.</strong> Categorie, referenti e soglie stanno in liste SharePoint modificabili da chi gestisce il servizio.</li><li><strong>Una sola notifica per evento.</strong> Il flusso confronta lo stato precedente e quello nuovo, così una modifica minore non genera messaggi.</li><li><strong>Errori visibili.</strong> Se un passaggio fallisce, un ramo dedicato avvisa chi mantiene il flusso.</li></ul>
<h2>Che cosa misurare</h2><p>Tempo di prima risposta, tempo di chiusura e numero di ticket riaperti, per categoria. Sono i dati che permettono di capire se il processo migliora davvero.</p>'''),
        en=dict(
            title='Automated IT tickets with Power Automate',
            card='A request comes in, gets logged, assigned and tracked to closure without manual email handovers.',
            lead='A flow that collects internal requests in one place, assigns them and notifies the right people.',
            body=lambda: '''<p class="note">Demo project: a generic process with invented data.</p>
<h2>The problem</h2><p>When requests arrive by email, phone and chat, it is hard to know how many there are, who owns them and which ones are stuck. The team needs a single log that stays current without asking people to enter the same information twice.</p>
<h2>How it works</h2>''' + flow([('1. Intake', 'A form asks for category, priority and description. Required fields prevent incomplete requests.'), ('2. Logging', 'Power Automate creates the SharePoint list item with status “New” and an opening date.'), ('3. Assignment', 'A mapping table links each category to an owner, so changing the owner does not mean editing the flow.'), ('4. Notification', 'Teams alerts the owner. The requester gets a confirmation and, on closure, the outcome.'), ('5. Follow-up', 'Every morning a scheduled flow lists tickets open past the agreed threshold.')])
            + table('Sample log, invented data', ['Ticket', 'Category', 'Priority', 'Status', 'Open for'], [['T-0142', 'ERP', 'High', 'In progress', '3 hours'], ['T-0143', 'Access', 'Medium', 'New', '1 hour'], ['T-0139', 'Printers', 'Low', 'Waiting for requester', '2 days'], ['T-0137', 'Reports', 'Medium', 'Closed', '1 day']])
            + '''<h2>Technical choices</h2><ul><li><strong>Rules live in data, not in the flow.</strong> Categories, owners and thresholds sit in SharePoint lists that the service owner can edit.</li><li><strong>One notification per event.</strong> The flow compares the previous and the new status, so a minor edit sends no message.</li><li><strong>Visible failures.</strong> If a step fails, a dedicated branch alerts whoever maintains the flow.</li></ul>
<h2>What to measure</h2><p>Time to first response, time to closure and number of reopened tickets, by category. These figures show whether the process is actually improving.</p>''')),
    dict(
        slug=('database-scacchi', 'chess-database'), tools='SQL Server · T-SQL',
        it=dict(
            title='Database per un torneo di scacchi',
            card='Schema relazionale, procedure e trigger per gestire iscrizioni, turni, risultati e classifica con spareggio.',
            lead='Un database SQL Server che copre il lavoro di un arbitro: iscrizioni, abbinamenti, risultati e classifica finale.',
            body=lambda: '''<h2>Il problema</h2><p>In un torneo i risultati si inseriscono in fretta e gli errori si pagano nella classifica. Il database deve impedire dati incoerenti e calcolare punti e spareggi sempre allo stesso modo.</p>
<h2>La struttura</h2><figure><img src="{root}images/torneo_scacchi.png" width="1410" height="1095" alt="Schema del database con le tabelle Tournaments, Registrations, Players e Matches"><figcaption>Quattro tabelle: tornei, iscrizioni, giocatori e partite.</figcaption></figure>
<h2>Che cosa ho fatto</h2><ul><li><strong>Vincoli.</strong> Un giocatore non può affrontare se stesso e il risultato può valere solo 1, 0,5 o 0.</li><li><strong>Inserimento controllato.</strong> Una procedura blocca la partita se uno dei due giocatori è già impegnato in quel turno.</li><li><strong>Classifica con spareggio Buchholz.</strong> A parità di punti conta la somma dei punti degli avversari incontrati, calcolata da una funzione dedicata.</li><li><strong>Storico delle correzioni.</strong> Un trigger registra il vecchio e il nuovo risultato ogni volta che una partita viene modificata.</li></ul>
<h2>Un esempio di codice</h2><p>Il trigger scrive nel registro solo quando il risultato cambia davvero.</p>''' + code(TRIGGER) + '''<h2>Che cosa migliorerei</h2><p>La procedura di inserimento oggi segnala l’errore con un messaggio. In un’applicazione userei <code>THROW</code> e una transazione, così chi la richiama riceve un errore gestibile e due inserimenti contemporanei non possono aggirare il controllo.</p>
<p><a class="button" href="''' + CHESS + '''">Codice SQL su GitHub</a></p>'''),
        en=dict(
            title='Chess tournament database',
            card='Relational schema, procedures and triggers for registrations, rounds, results and tie-break standings.',
            lead='A SQL Server database covering an arbiter’s work: registrations, pairings, results and final standings.',
            body=lambda: '''<h2>The problem</h2><p>Tournament results are entered in a hurry, and mistakes show up in the standings. The database has to prevent inconsistent data and compute points and tie-breaks the same way every time.</p>
<h2>The structure</h2><figure><img src="{root}images/torneo_scacchi.png" width="1410" height="1095" alt="Database schema with the Tournaments, Registrations, Players and Matches tables"><figcaption>Four tables: tournaments, registrations, players and matches.</figcaption></figure>
<h2>What I did</h2><ul><li><strong>Constraints.</strong> A player cannot face themselves, and a result can only be 1, 0.5 or 0.</li><li><strong>Checked inserts.</strong> A procedure blocks a match if either player is already playing in that round.</li><li><strong>Standings with Buchholz tie-break.</strong> When points are equal, the sum of the opponents’ points decides, computed by a dedicated function.</li><li><strong>Correction history.</strong> A trigger records the old and new result whenever a match is edited.</li></ul>
<h2>Code sample</h2><p>The trigger writes to the log only when the result has really changed.</p>''' + code(TRIGGER) + '''<h2>What I would improve</h2><p>The insert procedure currently reports errors with a message. In an application I would use <code>THROW</code> and a transaction, so the caller gets an error it can handle and two simultaneous inserts cannot bypass the check.</p>
<p><a class="button" href="''' + CHESS + '''">SQL code on GitHub</a></p>''')),
    dict(
        slug=('voli-usa', 'us-flights'), tools='Power BI',
        it=dict(
            title='Ritardi e cancellazioni dei voli USA',
            card='Un report Power BI su 5,3 milioni di voli del 2015, per capire quando e perché si cancella o si arriva tardi.',
            lead='Un report Power BI in cinque pagine su voli, ritardi, cancellazioni, rotte e compagnie aeree.',
            body=lambda: '''<h2>La domanda</h2><p>In quali mesi un volo rischia di più la cancellazione, e quanto pesa il maltempo?</p>
<h2>Che cosa ho fatto</h2><p>Ho costruito un report con filtri per compagnia, aeroporto e mese. Le pagine passano dalla panoramica al dettaglio: ritardi per data e fascia oraria, motivi di cancellazione, rotte più frequenti e confronto tra compagnie.</p>
<figure><img src="{root}images/voli-rotte.png" width="497" height="340" alt="Mappa delle dieci rotte più frequenti negli Stati Uniti"><figcaption>Dettaglio del report: le dieci rotte più frequenti.</figcaption></figure>
<h2>Che cosa emerge</h2>''' + bars('Voli cancellati per mese, 2015', ['Mese', 'Quota'], ['Gen', 'Feb', 'Mar', 'Apr', 'Mag', 'Giu', 'Lug', 'Ago', 'Set', 'Ott', 'Nov', 'Dic'], 'it') + '''<ul><li><strong>Febbraio è il mese peggiore:</strong> 4,78% di voli cancellati. Tre cancellazioni su quattro sono dovute al maltempo.</li><li><strong>Nel complesso si cancella poco:</strong> 87.430 voli su 5.332.914, cioè l’1,64%.</li><li><strong>I ritardi sono più comuni:</strong> 966.261 voli sono arrivati con oltre 15 minuti di ritardo, il 18,5% di quelli atterrati regolarmente.</li></ul>
<h2>Attenzione ai dati</h2><p>A ottobre gli aeroporti sono indicati con codici numerici invece delle sigle di tre lettere, quindi non si collegano alla tabella degli aeroporti. I totali del report escludono quel mese; il grafico qui sopra lo include, perché la quota di cancellazioni non dipende dall’aeroporto.</p>'''),
        en=dict(
            title='US flight delays and cancellations',
            card='A Power BI report on 5.3 million flights from 2015, showing when and why flights are cancelled or late.',
            lead='A five-page Power BI report on flights, delays, cancellations, routes and airlines.',
            body=lambda: '''<h2>The question</h2><p>In which months is a flight most likely to be cancelled, and how much does bad weather matter?</p>
<h2>What I did</h2><p>I built a report with filters for airline, airport and month. Pages move from overview to detail: delays by date and time of day, cancellation reasons, busiest routes and a comparison between airlines.</p>
<figure><img src="{root}images/voli-rotte.png" width="497" height="340" alt="Map of the ten busiest routes in the United States"><figcaption>Report detail: the ten busiest routes.</figcaption></figure>
<h2>What the data shows</h2>''' + bars('Cancelled flights by month, 2015', ['Month', 'Share'], ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 'en') + '''<ul><li><strong>February is the worst month:</strong> 4.78% of flights cancelled. Three out of four cancellations were due to weather.</li><li><strong>Overall, cancellations are rare:</strong> 87,430 flights out of 5,332,914, or 1.64%.</li><li><strong>Delays are more common:</strong> 966,261 flights arrived more than 15 minutes late, 18.5% of those that landed as planned.</li></ul>
<h2>A data caveat</h2><p>In October, airports appear as numeric codes instead of three-letter codes, so they do not match the airports table. The report totals exclude that month; the chart above includes it, because the cancellation share does not depend on the airport.</p>''')),
]

HOME = {
    'it': dict(
        title='Matteo Cucchiaro | IT Business Analyst', desc='IT Business Analyst: RAG ibrido, agenti AI, integrazioni MCP, SQL e automazione dei processi. Progetti e scelte tecniche.',
        role='IT Business Analyst',
        intro=['Sono un IT Business Analyst con una laurea magistrale in Ingegneria Gestionale. Analizzo processi, sviluppo su database e costruisco soluzioni AI che dialogano con dati e applicativi.',
               'Qui trovi i miei progetti su RAG, agenti e integrazioni MCP, insieme ai lavori su dati e processi.'],
        see='Vedi i progetti',
        facts=[('Ruolo attuale', 'IT Business Analyst, Snaidero Cucine'), ('Formazione', 'Laurea magistrale in Ingegneria Gestionale'), ('Su cosa punto', 'AI collegata a dati e applicativi'), ('Sede', 'Gemona del Friuli (UD)')],
        projects_intro='Collegare i modelli ai dati e agli strumenti, mantenendo il controllo su fonti e operazioni.',
        data_title='Dati e processi', data_intro='Le basi su cui l’AI funziona: processi chiari, database solidi e dati verificati.',
        ai_title='L’AI è la direzione in cui sto crescendo',
        ai_intro='Mi interessa l’AI che entra nei processi e lavora con dati reali. Studio le tecnologie, le provo in piccoli prototipi e ne misuro i limiti prima di proporle.',
        ai=[('Dati collegati', 'Un modello è utile quando raggiunge le informazioni giuste. Per questo unisco ricerca vettoriale e database relazionali.'), ('Strumenti definiti', 'Con MCP l’assistente usa operazioni precise sugli applicativi, senza accesso libero ai sistemi.'), ('Decisioni alle persone', 'L’AI cerca, collega e prepara. Le operazioni che contano richiedono una conferma.'), ('Prove prima della fiducia', 'Domande di riferimento, fonti citate e casi senza risposta mostrano se il sistema regge.')],
        skills=[('AI applicata', 'RAG ibrido, ricerca vettoriale, server MCP, agenti con strumenti, modelli locali'), ('Dati e database', 'SQL Server, T-SQL, modellazione relazionale, stored procedure, trigger'), ('Processi e automazione', 'analisi dei processi, Power Automate, SharePoint, integrazione tra applicativi'), ('Sviluppo e analisi', 'Python, R, Excel, Power BI, Tableau')],
        about=[('Esperienza', [('IT Business Analyst, Snaidero Cucine', 'da maggio 2026', 'Analisi dei processi, sviluppo su database, automazione e integrazione dell’AI.'), ('Tirocinio nei sistemi informativi, Gruppo Pittini', 'giugno e luglio 2016', 'Help desk, postazioni di lavoro, SQL e backup dei server.')]),
               ('Formazione', [('Laurea magistrale in Ingegneria Gestionale', 'Università degli Studi di Udine', 'Basi di dati, ricerca operativa, statistica applicata e modelli di supporto alle decisioni.'), ('Laurea triennale in Ingegneria Gestionale', 'Università degli Studi di Udine', 'Programmazione, strutture dati, organizzazione della produzione e qualità.'), ('Certificazione Microsoft PL-300', '2025', 'Analisi dei dati con Power BI.'), ('Diploma in Sistemi Informativi Aziendali', 'ISIS Magrini Marchetti', '')])],
        others_title='Altri progetti',
        others=[('Modelli di ottimizzazione', 'Localizzazione di impianti, produzione, bin packing, knapsack e vertex coloring in CPLEX.', 'Codice', GITHUB + '/Projects'),
                ('Confronto tra rgenoud e BFGS', 'Algoritmi genetici e metodi basati sul gradiente a confronto in R. Progetto di gruppo.', 'PDF', 'assets/documents/rgenoud.pdf'),
                ('Mappatura dei processi con Qualigram', 'Processi di un’azienda manifatturiera descritti su più livelli. Progetto di gruppo.', 'PDF', 'assets/documents/qualigram.pdf'),
                ('Tecnologie solari a inseguimento e concentrazione', 'Tesi di laurea triennale, con l’analisi di due impianti in funzione.', 'PDF', 'assets/documents/fotovoltaico.pdf'),
                ('Monitoraggio di un portafoglio in Excel', 'Rendimento, TIR e scostamento dai pesi obiettivo. Dati interamente fittizi.', 'Excel', 'assets/documents/portafoglio.xlsx')],
        contact_title='Parliamo di dati, processi e AI', contact='Scrivimi per approfondire un progetto o confrontarci su una scelta tecnica.', mail='Scrivimi un’email'),
    'en': dict(
        title='Matteo Cucchiaro | IT Business Analyst', desc='IT Business Analyst: hybrid RAG, AI agents, MCP integrations, SQL and process automation. Projects and technical choices.',
        role='IT Business Analyst',
        intro=['I am an IT Business Analyst with a master’s degree in Management Engineering. I analyse processes, develop on databases and build AI solutions that talk to data and applications.',
               'Here you will find my projects on RAG, agents and MCP integrations, alongside work on data and processes.'],
        see='See the projects',
        facts=[('Current role', 'IT Business Analyst, Snaidero Cucine'), ('Education', 'Master’s degree in Management Engineering'), ('Focus', 'AI connected to data and applications'), ('Location', 'Gemona del Friuli, Italy')],
        projects_intro='Connecting models to data and tools, while keeping control over sources and operations.',
        data_title='Data and processes', data_intro='The foundations AI relies on: clear processes, solid databases and verified data.',
        ai_title='AI is where I am growing',
        ai_intro='I am interested in AI that becomes part of a process and works with real data. I study the technologies, try them in small prototypes and measure their limits before proposing them.',
        ai=[('Connected data', 'A model is useful when it reaches the right information. That is why I combine vector search with relational databases.'), ('Defined tools', 'With MCP, the assistant uses precise operations on applications, without free access to systems.'), ('People decide', 'AI searches, connects and prepares. Operations that matter require confirmation.'), ('Testing before trust', 'Reference questions, cited sources and unanswerable cases show whether the system holds up.')],
        skills=[('Applied AI', 'hybrid RAG, vector search, MCP servers, agents with tools, local models'), ('Data and databases', 'SQL Server, T-SQL, relational modelling, stored procedures, triggers'), ('Processes and automation', 'process analysis, Power Automate, SharePoint, application integration'), ('Development and analysis', 'Python, R, Excel, Power BI, Tableau')],
        about=[('Experience', [('IT Business Analyst, Snaidero Cucine', 'since May 2026', 'Process analysis, database development, automation and AI integration.'), ('IT department internship, Gruppo Pittini', 'June and July 2016', 'Help desk, workstation setup, SQL and server backups.')]),
               ('Education', [('Master’s degree in Management Engineering', 'University of Udine', 'Databases, operations research, applied statistics and decision support models.'), ('Bachelor’s degree in Management Engineering', 'University of Udine', 'Programming, data structures, production management and quality.'), ('Microsoft PL-300 certification', '2025', 'Data analysis with Power BI.'), ('High school diploma in Business Information Systems', 'ISIS Magrini Marchetti', '')])],
        others_title='Other projects',
        others=[('Optimisation models', 'Facility location, production planning, bin packing, knapsack and vertex coloring in CPLEX.', 'Code', GITHUB + '/Projects'),
                ('Comparing rgenoud and BFGS', 'Genetic algorithms and gradient-based methods compared in R. Group project.', 'PDF, Italian', 'assets/documents/rgenoud.pdf'),
                ('Process mapping with Qualigram', 'A manufacturing company’s processes described at several levels. Group project.', 'PDF, Italian', 'assets/documents/qualigram.pdf'),
                ('Solar tracking and concentration technologies', 'Bachelor’s thesis, with an analysis of two operating plants.', 'PDF, Italian', 'assets/documents/fotovoltaico.pdf'),
                ('Portfolio tracking in Excel', 'Return, IRR and deviation from target weights. Entirely fictitious data.', 'Excel, Italian', 'assets/documents/portafoglio.xlsx')],
        contact_title='Let’s talk about data, processes and AI', contact='Write to me to discuss a project or compare notes on a technical choice.', mail='Send me an email'),
}


def path_for(lang, case=None):
    if case is None:
        return 'index.html' if lang == 'it' else 'en/index.html'
    return ('progetti/' + case['slug'][0] if lang == 'it' else 'en/projects/' + case['slug'][1]) + '.html'


def public(path):
    return BASE + path.removesuffix('index.html')


def shell(lang, case, title, desc, content):
    ui, path = UI[lang], path_for(lang, case)
    root = '../' * path.count('/')
    home = root + path_for(lang)
    alternate = path_for(ui['other_lang'], case)
    page = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#14427d">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{public(path)}">
<link rel="alternate" hreflang="{lang}" href="{public(path)}">
<link rel="alternate" hreflang="{ui['other_lang']}" href="{public(alternate)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{public(path)}">
<meta property="og:image" content="{BASE}images/anteprima-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">{ui['skip']}</a>
<header class="site-header dark"><div class="wrap">
<a class="site-name" href="{home}">Matteo Cucchiaro</a>
<button class="menu-button" type="button" aria-expanded="false" aria-controls="menu" hidden>Menu</button>
<nav id="menu" aria-label="{ui['nav']}">
<a href="{home}#progetti">{ui['projects']}</a>
<a href="{home}#approccio">{ui['approach']}</a>
<a href="{home}#dati">{ui['data']}</a>
<a href="{home}#competenze">{ui['skills']}</a>
<a href="{home}#profilo">{ui['about']}</a>
<a href="{home}#contatti">{ui['contact']}</a>
</nav>
<a class="lang" href="{root}{alternate}" lang="{ui['other_lang']}" hreflang="{ui['other_lang']}">{ui['other']}</a>
</div></header>
<script src="{root}assets/js/menu.js"></script>
{content}
<footer class="site-footer"><div class="wrap"><span>Matteo Cucchiaro</span><span>{ui['foot']}</span></div></footer>
</body>
</html>
'''
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page.replace('{root}', root), encoding='utf-8', newline='\n')
    return path


def tools(case, lang):
    return '<ul class="tools">' + ''.join(f'<li>{t}</li>' for t in case.get('tools_' + lang, case['tools']).split(' · ')) + '</ul>'


def home(lang):
    t, ui = HOME[lang], UI[lang]
    root = '' if lang == 'it' else '../'
    cards = []
    for case, draw in zip(CASES, art.CARDS):
        c, url = case[lang], root + path_for(lang, case)
        cards.append(f'<a class="card" href="{url}">{draw(lang, CANCELLED)}<div class="card-text"><h3>{c["title"]}</h3><p>{c["card"]}</p>'
                     f'{tools(case, lang)}<span class="more">{ui["read"]}</span></div></a>\n')
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in t['facts'])
    approach = ''.join(f'<div class="tile"><h3>{a}</h3><p>{b}</p></div>' for a, b in t['ai'])
    skills = ''.join(f'<div><h3>{a}</h3><ul>' + ''.join(f'<li>{x[0].upper() + x[1:]}</li>' for x in b.split(', ')) + '</ul></div>' for a, b in t['skills'])
    about = ''
    for heading, items in t['about']:
        about += f'<div><h3>{heading}</h3>' + ''.join(f'<div class="job"><strong>{a}</strong><span>{b}</span>{f"<p>{d}</p>" if d else ""}</div>' for a, b, d in items) + '</div>'
    others = ''.join(f'<li><strong>{a}</strong><span>{b}</span><a href="{u if u.startswith("http") else root + u}" aria-label="{c}: {escape(a)}">{c}</a></li>' for a, b, c, u in t['others'])
    content = f'''<main id="main">
<section class="hero dark"><div class="wrap hero-main"><div class="hero-text"><h1>Matteo Cucchiaro</h1><p class="role">{t['role']}</p>{''.join(f'<p>{p}</p>' for p in t['intro'])}
<div class="actions"><a class="button primary" href="#progetti">{t['see']}</a><a class="button" href="{LINKEDIN}">LinkedIn</a></div></div>
{art.hero(lang, CANCELLED)}</div>
<div class="facts"><dl class="wrap">{facts}</dl></div></section>
<section class="section" id="progetti"><div class="wrap"><h2>{ui['projects']}</h2><p class="section-intro">{t['projects_intro']}</p>
<div class="projects ai">
{''.join(cards[:4])}</div></div></section>
<section class="section approach dark" id="approccio"><div class="wrap split"><div><h2>{t['ai_title']}</h2><p class="section-intro">{t['ai_intro']}</p></div><div class="tiles">{approach}</div></div></section>
<section class="section" id="dati"><div class="wrap"><h2>{t['data_title']}</h2><p class="section-intro">{t['data_intro']}</p>
<div class="projects data">
{''.join(cards[4:])}</div></div></section>
<section class="section ice" id="competenze"><div class="wrap"><h2>{ui['skills']}</h2><div class="skills">{skills}</div></div></section>
<section class="section" id="profilo"><div class="wrap"><h2>{ui['about']}</h2><div class="about">{about}</div></div></section>
<section class="section aqua" id="altri-progetti"><div class="wrap"><h2>{t['others_title']}</h2><ul class="others">{others}</ul></div></section>
<section class="contact dark" id="contatti"><div class="wrap split"><div><h2>{t['contact_title']}</h2><p class="section-intro">{t['contact']}</p>
<div class="actions"><a class="button primary" href="mailto:{EMAIL}">{t['mail']}</a><a class="button" href="{LINKEDIN}">LinkedIn</a><a class="button" href="{GITHUB}">GitHub</a></div></div>
{art.closing()}</div></section>
</main>'''
    return shell(lang, None, t['title'], t['desc'], content)


def case_page(lang, index):
    case, ui = CASES[index], UI[lang]
    c, following = case[lang], CASES[(index + 1) % len(CASES)]
    content = f'''<main id="main">
<div class="case-top dark"><div class="wrap"><div><p class="crumb"><a href="../index.html#progetti">{ui['back']}</a></p>
<h1>{c['title']}</h1><p class="lead">{c['lead']}</p>{tools(case, lang)}</div>
{art.CARDS[index](lang, CANCELLED)}</div></div>
<div class="case">
{c['body']()}
<p class="next">{ui['next']}: <a href="{Path(path_for(lang, following)).name}">{following[lang]['title']}</a></p>
</div></main>'''
    return shell(lang, case, c['title'] + ' | Matteo Cucchiaro', c['card'], content)


def main():
    paths = []
    for lang in ('it', 'en'):
        paths.append(home(lang))
        paths += [case_page(lang, i) for i in range(len(CASES))]
    urls = ''.join(f'<url><loc>{public(p)}</loc></url>\n' for p in paths)
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n', encoding='utf-8', newline='\n')
    print(len(paths), 'pagine generate')


if __name__ == '__main__':
    main()
