"""Prove delle demo AI. Uso, dalla root: python tests/test_demo.py"""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'projects/rag-ibrido'), str(ROOT / 'projects/server-mcp')]
import rag_ibrido as rag
import server


class Rag(unittest.TestCase):
    def test_unisce_dati_e_documenti(self):
        righe, testi = rag.cerca('Quali pompe hanno la manutenzione scaduta e che cosa devo fare?', *rag.prepara())
        self.assertEqual([r[0] for r in righe], ['P-01', 'P-03'])
        self.assertEqual([t[1] for t in testi], ['MAN-01'])

    def test_il_tipo_cambia_la_fonte(self):
        righe, testi = rag.cerca('Quali compressori hanno la manutenzione scaduta?', *rag.prepara())
        self.assertEqual(([r[0] for r in righe], testi[0][1]), (['C-01'], 'MAN-02'))

    def test_non_risponde_senza_fonti(self):
        self.assertIn('non presente', rag.contesto('Qual è il prezzo del caffè?', *rag.prepara()))


class Mcp(unittest.TestCase):
    def setUp(self):
        self.db = server.apri(':memory:')
        self.addCleanup(self.db.close)

    def chiama(self, nome, **p):
        r = server.rispondi(self.db, {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': nome, 'arguments': p}})['result']
        return r['isError'], r['structuredContent']

    def test_avvio_e_strumenti(self):
        r = server.rispondi(self.db, {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18'}})
        self.assertEqual(r['result']['protocolVersion'], '2025-06-18')
        self.assertIsNone(server.rispondi(self.db, {'jsonrpc': '2.0', 'method': 'notifications/initialized'}))
        self.assertEqual(len(server.rispondi(self.db, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})['result']['tools']), 2)

    def test_la_bozza_non_prenota_senza_persona(self):
        errore, bozza = self.chiama('prepara_prenotazione', sala='Quercia', giorno='2026-12-10')
        self.assertFalse(errore)
        self.assertEqual(bozza['stato'], 'da confermare')
        self.assertEqual(len(self.chiama('sale_libere', giorno='2026-12-10', posti=10)[1]['sale']), 2)
        self.chiama('prepara_prenotazione', sala='Quercia', giorno='2026-12-10')
        self.assertIn('confermata', server.conferma(self.db, bozza['bozza']))
        self.assertIn('già', server.conferma(self.db, bozza['bozza'] + 1))
        self.assertEqual([s['sala'] for s in self.chiama('sale_libere', giorno='2026-12-10', posti=10)[1]['sale']], ['Tiglio'])

    def test_rifiuta_e_registra(self):
        casi = [('elimina_tutto', {}), ('sale_libere', {'giorno': '10/12/2026', 'posti': 4}), ('sale_libere', {'giorno': '2026-12-10', 'posti': 0}),
                ('sale_libere', {'giorno': '2026-12-10', 'posti': 4, 'sql': 'DROP TABLE sale'}), ('prepara_prenotazione', {'sala': "x' OR 1=1", 'giorno': '2026-12-10'})]
        for nome, p in casi:
            self.assertTrue(self.chiama(nome, **p)[0], (nome, p))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM registro WHERE esito = 'errore'").fetchone()[0], len(casi))


if __name__ == '__main__':
    unittest.main()
