import unittest

from sistema_compras import (
    FRETE_FIXO,
    Carrinho,
    interpretar_preco,
)


def carrinho_com(*itens):
    c = Carrinho()
    for nome, preco, qtd in itens:
        c.adicionar(nome, preco, qtd)
    return c


class TestValorTotal(unittest.TestCase):
    def test_um_item(self):
        c = carrinho_com(("Teclado", 150.0, 2))
        self.assertAlmostEqual(c.calcular_total(), 300.0)

    def test_varios_itens_com_valores_diferentes(self):
        c = carrinho_com(("Mouse", 49.90, 1), ("Cabo", 12.50, 4), ("Monitor", 800.0, 1))
        self.assertAlmostEqual(c.calcular_total(), 899.90)

    def test_carrinho_vazio_tem_total_zero(self):  
        self.assertEqual(Carrinho().calcular_total(), 0.0)


class TestDesconto(unittest.TestCase):
    def test_sem_desconto_abaixo_de_200(self):  
        c = carrinho_com(("Item", 199.99, 1))
        self.assertAlmostEqual(c.calcular_desconto(), 0.0)

    def test_desconto_5_por_cento_em_200_exatos(self): 
        c = carrinho_com(("Item", 200.0, 1))
        self.assertAlmostEqual(c.calcular_desconto(), 10.0)

    def test_desconto_10_por_cento_em_500_exatos(self): 
        c = carrinho_com(("Item", 500.0, 1))
        self.assertAlmostEqual(c.calcular_desconto(), 50.0)
        self.assertAlmostEqual(c.total_com_desconto(), 450.0)

    def test_desconto_15_por_cento_acima_de_1000(self):
        c = carrinho_com(("Notebook", 1500.0, 2))  
        self.assertAlmostEqual(c.calcular_desconto(), 450.0)
        self.assertAlmostEqual(c.total_com_desconto(), 2550.0)


    def test_desconto_15_por_cento_em_1000_exatos(self): 
        c = carrinho_com(("Item", 1000.0, 1))
        self.assertAlmostEqual(c.calcular_desconto(), 150.0)


class TestFrete(unittest.TestCase):
    def test_frete_gratis_em_compra_grande(self):
        c = carrinho_com(("Teclado", 150.0, 2)) 
        self.assertTrue(c.tem_frete_gratis())
        self.assertEqual(c.calcular_frete(), 0.0)
        self.assertAlmostEqual(c.total_final(), 285.0)

    def test_cobra_frete_em_compra_pequena(self):
        c = carrinho_com(("Cabo", 30.0, 1))
        self.assertFalse(c.tem_frete_gratis())
        self.assertEqual(c.calcular_frete(), FRETE_FIXO)
        self.assertAlmostEqual(c.total_final(), 30.0 + FRETE_FIXO)

    def test_limite_do_frete_gratis_usa_valor_com_desconto(self):  
        self.assertTrue(carrinho_com(("Item", 263.16, 1)).tem_frete_gratis())
        self.assertFalse(carrinho_com(("Item", 263.15, 1)).tem_frete_gratis())

    def test_carrinho_vazio_nao_cobra_frete(self):  
        self.assertEqual(Carrinho().calcular_frete(), 0.0)


class TestAgrupamento(unittest.TestCase):
    def test_mesmo_produto_soma_quantidade(self):
        c = carrinho_com(("RTX 5060", 4179.0, 2), ("RTX 5060", 4179.0, 2))
        self.assertEqual(len(c.itens), 1)
        self.assertEqual(c.itens[0].quantidade, 4)
        self.assertAlmostEqual(c.calcular_total(), 16716.0)

    def test_ignora_maiusculas_e_espacos_no_nome(self):
        c = carrinho_com(("Mouse", 50.0, 1), ("  mouse ", 50.0, 3))
        self.assertEqual(len(c.itens), 1)
        self.assertEqual(c.itens[0].quantidade, 4)

    def test_mesmo_nome_com_preco_diferente_fica_separado(self):
        c = carrinho_com(("Mouse", 50.0, 1), ("Mouse", 70.0, 1))
        self.assertEqual(len(c.itens), 2)

    def test_produtos_diferentes_ficam_separados(self):
        c = carrinho_com(("Mouse", 50.0, 1), ("Teclado", 100.0, 1))
        self.assertEqual(len(c.itens), 2)


class TestInterpretarPreco(unittest.TestCase):
    def test_formatos_aceitos(self):
        self.assertAlmostEqual(interpretar_preco("3499"), 3499.0)
        self.assertAlmostEqual(interpretar_preco("3499.90"), 3499.90)
        self.assertAlmostEqual(interpretar_preco("3499,90"), 3499.90)
        self.assertAlmostEqual(interpretar_preco("3.499,00"), 3499.0)
        self.assertAlmostEqual(interpretar_preco("R$ 1.234.567,89"), 1234567.89)

    def test_texto_invalido_lanca_erro(self):
        with self.assertRaises(ValueError):
            interpretar_preco("abc")


class TestEntradasInvalidas(unittest.TestCase):
    def test_preco_negativo_lanca_erro(self):
        with self.assertRaises(ValueError):
            Carrinho().adicionar("Item", -10.0, 1)

    def test_preco_zero_lanca_erro(self):
        with self.assertRaises(ValueError):
            Carrinho().adicionar("Item", 0, 1)

    def test_quantidade_zero_lanca_erro(self):
        with self.assertRaises(ValueError):
            Carrinho().adicionar("Item", 10.0, 0)

    def test_nome_vazio_lanca_erro(self):
        with self.assertRaises(ValueError):
            Carrinho().adicionar("   ", 10.0, 1)

    def test_item_invalido_nao_entra_no_carrinho(self):
        c = Carrinho()
        with self.assertRaises(ValueError):
            c.adicionar("Item", -1.0, 1)
        self.assertTrue(c.vazio())


if __name__ == "__main__":
    unittest.main()
