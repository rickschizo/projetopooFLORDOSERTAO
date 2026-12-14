"""Classe principal do sistema: guarda o catálogo e cuida dos arquivos."""

from modelo.excecoes import (
    FloriculturaError,
    ItemDuplicadoError,
    ItemNaoEncontradoError,
    PedidoVazioError,
)
from modelo.item_flor import Arranjo, FlorAvulsa
from modelo.pedido import Pedido


class Floricultura:
    """Floricultura Flor do Sertão.

    - O catálogo é um dicionário {codigo: item} privado (agregação: os itens
      existem independentemente da floricultura).
    - Os pedidos feitos nesta execução ficam na lista 'pedidos'; os totais
      gerais são sempre lidos do arquivo pedidos.txt.
    """

    def __init__(
        self,
        nome_floricultura="Flor do Sertão",
        arquivo_catalogo="catalogo.txt",
        arquivo_pedidos="pedidos.txt",
    ):
        self.nome_floricultura = nome_floricultura
        self.__catalogo = {}
        self.pedidos = []
        self.__arquivo_catalogo = arquivo_catalogo
        self.__arquivo_pedidos = arquivo_pedidos
        self.linhas_ignoradas = 0  # quantas linhas ruins o último carregamento pulou

    # ---------------- catálogo ----------------
    def cadastrar_item(self, item):
        codigo = item.get_codigo()
        if codigo in self.__catalogo:
            raise ItemDuplicadoError(codigo)
        self.__catalogo[codigo] = item

    def buscar_item(self, codigo):
        codigo = str(codigo).strip()
        if codigo not in self.__catalogo:
            raise ItemNaoEncontradoError(codigo)
        return self.__catalogo[codigo]

    def remover_item(self, codigo):
        codigo = str(codigo).strip()
        if codigo not in self.__catalogo:
            raise ItemNaoEncontradoError(codigo)
        del self.__catalogo[codigo]

    def listar_catalogo(self):
        """Lista (nova) com os itens na ordem em que foram cadastrados."""
        return list(self.__catalogo.values())

    def buscar_por_nome(self, texto):
        """Itens cujo nome contém o texto, sem diferenciar maiúsculas/minúsculas."""
        texto = texto.strip().lower()
        return [
            item
            for item in self.__catalogo.values()
            if texto in item.get_nome().lower()
        ]

    # ---------------- pedidos ----------------
    def qtd_pedidos(self):
        """Quantidade de pedidos gravados (linhas do pedidos.txt)."""
        try:
            with open(self.__arquivo_pedidos, "r", encoding="utf-8") as arquivo:
                return sum(1 for linha in arquivo if linha.strip() != "")
        except FileNotFoundError:
            return 0

    def novo_pedido(self, cliente=""):
        """Cria um pedido com o próximo número (ainda não grava nada)."""
        return Pedido(self.qtd_pedidos() + 1, cliente)

    def registrar_pedido(self, pedido):
        if len(pedido.itens) == 0:
            raise PedidoVazioError()
        self.salvar_pedido(pedido)
        self.pedidos.append(pedido)

    def total_vendido(self):
        """Soma o 5º campo (total) de cada linha do pedidos.txt."""
        soma = 0.0
        try:
            with open(self.__arquivo_pedidos, "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    campos = linha.strip().split(";")
                    if len(campos) < 5:
                        continue
                    try:
                        soma += float(campos[4])
                    except ValueError:
                        continue  # linha estragada: ignora
        except FileNotFoundError:
            return 0.0
        return round(soma, 2)

    # ---------------- arquivos ----------------
    def salvar_catalogo(self):
        """Regrava o catalogo.txt inteiro (modo 'w')."""
        with open(self.__arquivo_catalogo, "w", encoding="utf-8") as arquivo:
            for item in self.__catalogo.values():
                arquivo.write(item.para_linha() + "\n")

    def carregar_catalogo(self):
        """Lê o catalogo.txt e refaz o catálogo. Devolve quantas linhas foram ignoradas.

        - Sem arquivo: começa vazio, sem erro.
        - Linha estragada ou com código repetido: pula e continua.
        """
        self.__catalogo = {}
        self.linhas_ignoradas = 0
        codigos_lidos = set()

        try:
            with open(self.__arquivo_catalogo, "r", encoding="utf-8") as arquivo:
                linhas = arquivo.readlines()
        except FileNotFoundError:
            return 0

        for linha in linhas:
            linha = linha.strip()
            if linha == "":
                continue
            campos = linha.split(";")
            try:
                tipo = campos[3]
                if tipo == "avulsa" and len(campos) == 4:
                    item = FlorAvulsa(campos[0], campos[1], float(campos[2]))
                elif tipo == "arranjo" and len(campos) == 5:
                    item = Arranjo(campos[0], campos[1], float(campos[2]), campos[4])
                else:
                    raise ValueError("tipo desconhecido ou campos faltando")
            except (IndexError, ValueError, FloriculturaError):
                self.linhas_ignoradas += 1
                continue

            if item.get_codigo() in codigos_lidos:
                self.linhas_ignoradas += 1
                continue
            codigos_lidos.add(item.get_codigo())
            self.__catalogo[item.get_codigo()] = item

        return self.linhas_ignoradas

    def salvar_pedido(self, pedido):
        """Acrescenta uma linha no pedidos.txt (modo 'a')."""
        with open(self.__arquivo_pedidos, "a", encoding="utf-8") as arquivo:
            arquivo.write(pedido.para_linha() + "\n")
