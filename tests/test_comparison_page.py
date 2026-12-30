import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from comparison_page import montar_pagina


class PaginaTest(unittest.TestCase):
    def test_mostra_player(self):
        pagina = montar_pagina([{"name": "Voz", "preview_url": "https://exemplo.test/a.mp3"}])
        self.assertIn('src="https://exemplo.test/a.mp3"', pagina)

    def test_escapa_texto_e_recusa_link_estranho(self):
        pagina = montar_pagina([{"name": "<script>", "preview_url": "javascript:alert(1)"}])
        self.assertNotIn("<script>", pagina)
        self.assertNotIn("javascript:", pagina)
        self.assertIn("Sem amostra.", pagina)


if __name__ == "__main__":
    unittest.main()
