"""Floricultura: guarda o catálogo e cuida dos arquivos."""

from modelo.excecoes import (FloriculturaError, ItemDuplicadoError,
                             ItemNaoEncontradoError, PedidoVazioError)
from modelo.item_flor import Arranjo, FlorAvulsa
from modelo.pedido import Pedido


class Floricultura:
    def __init__(self, nome_floricultura="Flor do Sertão",
                 arquivo_catalogo="catalogo.txt", arquivo_pedidos="pedidos.txt"):
        self.nome_floricultura = nome_floricultura
        self.__catalogo = {}  # {codigo: item}
        self.pedidos = []
        self.__arquivo_catalogo = arquivo_catalogo
        self.__arquivo_pedidos = arquivo_pedidos

    # ---------- catálogo ----------
    def cadastrar_item(self, item):
        if item.get_codigo() in self.__catalogo:
            raise ItemDuplicadoError(item.get_codigo())
        self.__catalogo[item.get_codigo()] = item

    def buscar_item(self, codigo):
        if codigo not in self.__catalogo:
            raise ItemNaoEncontradoError(codigo)
        return self.__catalogo[codigo]

    def remover_item(self, codigo):
        self.buscar_item(codigo)  # lança ItemNaoEncontradoError se não existir
        del self.__catalogo[codigo]

    def listar_catalogo(self):
        return list(self.__catalogo.values())

    def buscar_por_nome(self, texto):
        texto = texto.strip().lower()
        return [i for i in self.__catalogo.values() if texto in i.get_nome().lower()]

    # ---------- pedidos ----------
    def __ler_pedidos(self):
        """Campos de cada linha do pedidos.txt (lista vazia se o arquivo não existe)."""
        try:
            with open(self.__arquivo_pedidos, "r", encoding="utf-8") as arquivo:
                return [linha.strip().split(";") for linha in arquivo if linha.strip()]
        except FileNotFoundError:
            return []

    def qtd_pedidos(self):
        return len(self.__ler_pedidos())

    def total_vendido(self):
        return round(sum(float(campos[4]) for campos in self.__ler_pedidos()), 2)

    def novo_pedido(self, cliente=""):
        return Pedido(self.qtd_pedidos() + 1, cliente)

    def registrar_pedido(self, pedido):
        if not pedido.itens:
            raise PedidoVazioError()
        self.salvar_pedido(pedido)
        self.pedidos.append(pedido)

    # ---------- arquivos ----------
    def salvar_catalogo(self):
        with open(self.__arquivo_catalogo, "w", encoding="utf-8") as arquivo:
            for item in self.__catalogo.values():
                arquivo.write(item.para_linha() + "\n")

    def carregar_catalogo(self):
        """Lê o catalogo.txt. Devolve quantas linhas foram ignoradas (estragadas ou repetidas)."""
        self.__catalogo = {}
        try:
            with open(self.__arquivo_catalogo, "r", encoding="utf-8") as arquivo:
                linhas = arquivo.readlines()
        except FileNotFoundError:
            return 0  # sem arquivo: começa vazio

        ignoradas = 0
        codigos_lidos = set()
        for linha in linhas:
            campos = linha.strip().split(";")
            if campos == [""]:
                continue  # linha em branco
            try:
                if campos[3] == "avulsa":
                    item = FlorAvulsa(campos[0], campos[1], float(campos[2]))
                elif campos[3] == "arranjo":
                    item = Arranjo(campos[0], campos[1], float(campos[2]), campos[4])
                else:
                    raise ValueError("tipo desconhecido")
                if item.get_codigo() in codigos_lidos:
                    raise ValueError("código repetido")
            except (IndexError, ValueError, FloriculturaError):
                ignoradas += 1
                continue
            codigos_lidos.add(item.get_codigo())
            self.__catalogo[item.get_codigo()] = item
        return ignoradas

    def salvar_pedido(self, pedido):
        with open(self.__arquivo_pedidos, "a", encoding="utf-8") as arquivo:
            arquivo.write(pedido.para_linha() + "\n")
