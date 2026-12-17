import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main  # noqa: E402


class TestAnalise(unittest.TestCase):
    def test_texto_simples_com_rotulo_e_titulo(self):
        d = main.analisar("titulo: Fluxo\nA -> B : vai\nB -> C\n")
        self.assertEqual(d.titulo, "Fluxo")
        self.assertEqual(d.nos, ["A", "B", "C"])
        self.assertEqual(d.setas[0], ("A", "B", "vai"))

    def test_no_isolado_e_comentario(self):
        d = main.analisar("# comentário\nSozinho\nA -> B\n")
        self.assertIn("Sozinho", d.nos)

    def test_json(self):
        d = main.analisar('{"titulo":"T","nos":["A"],'
                          '"setas":[{"de":"A","para":"B","rotulo":"x"}]}')
        self.assertEqual(d.nos, ["A", "B"])
        self.assertEqual(d.setas, [("A", "B", "x")])

    def test_entrada_vazia_erro(self):
        with self.assertRaises(ValueError):
            main.analisar("  \n# só comentário\n")

    def test_ligacao_incompleta_erro(self):
        with self.assertRaises(ValueError):
            main.analisar("A -> \n")


class TestSvg(unittest.TestCase):
    def test_svg_valido_com_caixas_e_setas(self):
        svg = main.gerar_svg(main.analisar("titulo: T\nA -> B : oi\n"))
        raiz = ET.fromstring(svg)  # levanta se o XML for inválido
        self.assertTrue(raiz.tag.endswith("svg"))
        self.assertIn("marker-end", svg)
        self.assertIn(">A<", svg)
        self.assertIn("oi", svg)

    def test_escape_de_caracteres_especiais(self):
        svg = main.gerar_svg(main.analisar("A & B -> C <D>\n"))
        ET.fromstring(svg)
        self.assertIn("&amp;", svg)

    def test_temas_e_direcao_horizontal(self):
        d = main.analisar("A -> B\nB -> C\n")
        for tema in main.TEMAS:
            ET.fromstring(main.gerar_svg(d, tema=tema, direcao="horizontal"))

    def test_tema_invalido(self):
        with self.assertRaises(ValueError):
            main.gerar_svg(main.analisar("A -> B\n"), tema="inexistente")

    def test_ciclo_e_auto_ligacao_nao_travam(self):
        svg = main.gerar_svg(main.analisar("A -> B\nB -> A\nA -> A\n"))
        ET.fromstring(svg)

    def test_camadas_em_cadeia(self):
        camadas = main.calcular_camadas(main.analisar("A -> B\nB -> C\n"))
        self.assertLess(camadas["A"], camadas["B"])
        self.assertLess(camadas["B"], camadas["C"])


if __name__ == "__main__":
    unittest.main()
