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
    """Converte texto em preço. Aceita '3499', '3499.90', '3499,90' e '3.499,90'."""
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


if __name__ == "__main__":
    main()
