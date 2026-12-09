import unittest
from dataclasses import dataclass, field

# ---------------- Regras de negócio ----------------
FRETE_GRATIS_MINIMO = 250.00  
FRETE_FIXO = 20.00            


def percentual_desconto(total: float) -> float:
    if total >= 1000:
        return 0.15
    if total >= 500:
        return 0.10
    if total >= 200:
        return 0.05
    return 0.0


# ---------------- Modelo ----------------
@dataclass
class Item:
    nome: str
    preco: float
    quantidade: int

    def subtotal(self) -> float:
        return self.preco * self.quantidade


@dataclass
class Carrinho:
    itens: list = field(default_factory=list)

    def adicionar(self, nome: str, preco: float, quantidade: int) -> None:
        if not nome or not nome.strip():
            raise ValueError("O nome do produto não pode ser vazio.")
        if preco <= 0:
            raise ValueError("O preço deve ser maior que zero.")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        nome = nome.strip()

        for item in self.itens:
            if item.nome.lower() == nome.lower() and item.preco == preco:
                item.quantidade += quantidade
                return

        self.itens.append(Item(nome, preco, quantidade))

    def vazio(self) -> bool:
        return not self.itens

    def calcular_total(self) -> float:
        return sum(item.subtotal() for item in self.itens)

    def calcular_desconto(self) -> float:
        total = self.calcular_total()
        return total * percentual_desconto(total)

    def total_com_desconto(self) -> float:
        return self.calcular_total() - self.calcular_desconto()

    def tem_frete_gratis(self) -> bool:
        return self.total_com_desconto() >= FRETE_GRATIS_MINIMO

    def calcular_frete(self) -> float:
        if self.vazio() or self.tem_frete_gratis():
            return 0.0
        return FRETE_FIXO

    def total_final(self) -> float:
        return self.total_com_desconto() + self.calcular_frete()

    def exibir_resumo(self) -> None:
        total = self.calcular_total()
        print("\n========== RESUMO DA COMPRA ==========")
        largura = max(len(item.nome) for item in self.itens) + 2
        for item in self.itens:
            print(f"{item.nome:<{largura}}{item.quantidade} x R$ {item.preco:.2f} = R$ {item.subtotal():.2f}")
        print("--------------------------------------")
        print(f"Subtotal:        R$ {total:.2f}")
        print(f"Desconto ({percentual_desconto(total) * 100:.0f}%): -R$ {self.calcular_desconto():.2f}")
        if self.tem_frete_gratis():
            print("Frete:           GRÁTIS")
        else:
            print(f"Frete:           R$ {self.calcular_frete():.2f}")
        print(f"TOTAL A PAGAR:   R$ {self.total_final():.2f}")
        print("======================================")


# ---------------- Entrada de dados ----------------
def interpretar_preco(texto: str) -> float:
    limpo = texto.strip().replace("R$", "").replace(" ", "")
    if "," in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        raise ValueError(f"'{texto}' não é um preço válido.") from None


def adicionar_produto(carrinho: Carrinho) -> None:
    nome = input("Nome do produto: ").strip()
    try:
        preco = interpretar_preco(input("Preço unitário (R$): "))
        quantidade = int(input("Quantidade: "))
        carrinho.adicionar(nome, preco, quantidade)
    except ValueError as erro:
        print(f"Dados inválidos: {erro}")
        return

    print("Produto adicionado!")


def main() -> None:
    carrinho = Carrinho()

    while True:
        print("\n--- LOJA ---")
        print("1. Adicionar produto")
        print("2. Ver resumo / finalizar compra")
        print("0. Sair")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            adicionar_produto(carrinho)
        elif opcao == "2":
            if carrinho.vazio():
                print("Carrinho vazio.")
            else:
                carrinho.exibir_resumo()
        elif opcao == "0":
            print("Até logo!")
            break
        else:
            print("Opção inválida.")


# ---------------- Testes unitários ----------------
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


class TestFrete(unittest.TestCase):
    def test_frete_gratis_em_compra_grande(self):
        c = carrinho_com(("Teclado", 150.0, 2))  # 300 -> 285 com desconto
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
    main()