"""Itens vendidos pela floricultura: ItemFlor (abstrata), FlorAvulsa e Arranjo."""

import math
from abc import ABC, abstractmethod

from modelo.excecoes import (
    QuantidadeInvalidaError,
    TamanhoInvalidoError,
    ValorInvalidoError,
)


def formatar_moeda(valor):
    """Devolve o valor no formato brasileiro: 21.25 -> 'R$ 21,25'."""
    texto = f"{valor:,.2f}"  # 1,234.50
    texto = texto.replace(",", "#").replace(".", ",").replace("#", ".")
    return "R$ " + texto


class ItemFlor(ABC):
    """Classe abstrata: tudo que a floricultura vende é um ItemFlor.

    Não dá para criar um ItemFlor direto; só suas filhas (FlorAvulsa e Arranjo).
    Os atributos são privados (__) e só podem ser lidos/alterados pelos
    métodos get_/set_ (encapsulamento).
    """

    def __init__(self, codigo, nome, preco):
        self.__codigo = self._limpar_texto(codigo, "código")
        self.__nome = self._limpar_texto(nome, "nome")
        self.__preco = 0.0
        self.set_preco(preco)  # o __init__ reaproveita a validação do set_preco

    # ---------- métodos de apoio ----------
    @staticmethod
    def _limpar_texto(texto, campo):
        """Tira espaços e troca ';' por ',' (o ';' separa os campos nos arquivos)."""
        if not isinstance(texto, str) or texto.strip() == "":
            raise ValorInvalidoError(texto, f"O campo {campo} não pode ficar vazio.")
        return texto.strip().replace(";", ",")

    @staticmethod
    def _validar_quantidade(quantidade):
        """Quantidade precisa ser um número inteiro >= 1."""
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 1:
            raise QuantidadeInvalidaError(quantidade)

    # ---------- getters e setter ----------
    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_preco(self):
        return self.__preco

    def set_preco(self, novo):
        """Altera o preço; só aceita número maior que zero."""
        if (
            isinstance(novo, bool)
            or not isinstance(novo, (int, float))
            or not math.isfinite(novo)
            or novo <= 0
        ):
            raise ValorInvalidoError(
                novo, f"Preço inválido: {novo!r}. Informe um número maior que zero."
            )
        self.__preco = float(novo)

    # ---------- métodos abstratos (cada filha escreve o seu) ----------
    @abstractmethod
    def calcular_valor(self, quantidade):
        """Valor a pagar por 'quantidade' unidades deste item."""

    @abstractmethod
    def tipo(self):
        """Texto que identifica o tipo do item ('avulsa' ou 'arranjo')."""

    # ---------- métodos comuns ----------
    def para_linha(self):
        """Linha do catalogo.txt: codigo;nome;preco;tipo"""
        return f"{self.__codigo};{self.__nome};{self.__preco};{self.tipo()}"

    def __str__(self):
        return (
            f"{self.__codigo} - {self.__nome} - "
            f"{formatar_moeda(self.calcular_valor(1))} ({self.tipo()})"
        )


class FlorAvulsa(ItemFlor):
    """Flor vendida por unidade: valor = preço × quantidade."""

    def calcular_valor(self, quantidade):
        self._validar_quantidade(quantidade)
        return round(self.get_preco() * quantidade, 2)

    def tipo(self):
        return "avulsa"


class Arranjo(ItemFlor):
    """Arranjo para datas especiais: (preço base + acréscimo do tamanho) × quantidade."""

    ACRESCIMOS = {"P": 0, "M": 20, "G": 40}  # atributo de classe (dicionário)

    def __init__(self, codigo, nome, preco, tamanho):
        super().__init__(codigo, nome, preco)
        tamanho_limpo = str(tamanho).strip().upper()
        if tamanho_limpo not in Arranjo.ACRESCIMOS:
            raise TamanhoInvalidoError(tamanho, self.get_nome())
        self.__tamanho = tamanho_limpo

    def get_tamanho(self):
        return self.__tamanho

    def calcular_valor(self, quantidade):
        self._validar_quantidade(quantidade)
        preco_unidade = self.get_preco() + Arranjo.ACRESCIMOS[self.__tamanho]
        return round(preco_unidade * quantidade, 2)

    def tipo(self):
        return "arranjo"

    def para_linha(self):
        """Linha do catalogo.txt: codigo;nome;preco;arranjo;tamanho"""
        return super().para_linha() + f";{self.__tamanho}"

    def __str__(self):
        return (
            f"{self.get_codigo()} - {self.get_nome()} - "
            f"{formatar_moeda(self.calcular_valor(1))} (arranjo {self.__tamanho})"
        )
