"""Itens vendidos: ItemFlor (abstrata), FlorAvulsa e Arranjo."""

import math
from abc import ABC, abstractmethod

from modelo.excecoes import QuantidadeInvalidaError, TamanhoInvalidoError, ValorInvalidoError


def formatar_moeda(valor):
    """21.25 -> 'R$ 21,25'"""
    return "R$ " + f"{valor:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")


def validar_quantidade(quantidade):
    if not isinstance(quantidade, int) or quantidade < 1:
        raise QuantidadeInvalidaError(quantidade)


class ItemFlor(ABC):
    """Classe abstrata: só as filhas (FlorAvulsa e Arranjo) podem ser criadas."""

    def __init__(self, codigo, nome, preco):
        self.__codigo = codigo.strip().replace(";", ",")  # ';' separa os campos do arquivo
        self.__nome = nome.strip().replace(";", ",")
        self.set_preco(preco)  # reaproveita a validação

    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_preco(self):
        return self.__preco

    def set_preco(self, novo):
        if not isinstance(novo, (int, float)) or not 0 < novo < math.inf:
            raise ValorInvalidoError(novo, f"Preço inválido: {novo!r}. Informe um número maior que zero.")
        self.__preco = float(novo)

    @abstractmethod
    def calcular_valor(self, quantidade):
        pass

    @abstractmethod
    def tipo(self):
        pass

    def para_linha(self):
        return f"{self.__codigo};{self.__nome};{self.__preco};{self.tipo()}"

    def __str__(self):
        return f"{self.__codigo} - {self.__nome} - {formatar_moeda(self.calcular_valor(1))} ({self.tipo()})"


class FlorAvulsa(ItemFlor):
    """Vendida por unidade: preço × quantidade."""

    def calcular_valor(self, quantidade):
        validar_quantidade(quantidade)
        return round(self.get_preco() * quantidade, 2)

    def tipo(self):
        return "avulsa"


class Arranjo(ItemFlor):
    """(preço base + acréscimo do tamanho) × quantidade."""

    ACRESCIMOS = {"P": 0, "M": 20, "G": 40}

    def __init__(self, codigo, nome, preco, tamanho):
        super().__init__(codigo, nome, preco)
        tamanho = str(tamanho).strip().upper()
        if tamanho not in Arranjo.ACRESCIMOS:
            raise TamanhoInvalidoError(tamanho, self.get_nome())
        self.__tamanho = tamanho

    def get_tamanho(self):
        return self.__tamanho

    def calcular_valor(self, quantidade):
        validar_quantidade(quantidade)
        return round((self.get_preco() + Arranjo.ACRESCIMOS[self.__tamanho]) * quantidade, 2)

    def tipo(self):
        return "arranjo"

    def para_linha(self):
        return super().para_linha() + ";" + self.__tamanho

    def __str__(self):
        return (f"{self.get_codigo()} - {self.get_nome()} {self.__tamanho} - "
                f"{formatar_moeda(self.calcular_valor(1))} (arranjo)")