"""Salão: as mesas. Dono: Denis.

CONTRATO
- Salao(jogo)
- mesas: list[Mesa]   (config.n_mesas mesas, numeradas a partir de 1)
- mesa(numero) -> Mesa
- sentar(id_pedido) -> int | None
    Tenta pegar uma mesa: jogo.recursos['mesas'].tentar(); se deu, escolhe uma LIVRE, faz
    LIVRE -> ESPERANDO, grava pedido_id e devolve o número. None se não há mesa (o cliente vai embora).
- transicionar(numero, de, para) -> bool
    Só vale se o estado ainda for 'de'; True só para quem ganhou. ÚNICA forma de mudar o estado.
    Quando 'para' é LIVRE: limpa pedido_id, prato e termina_em e chama
    jogo.recursos['mesas'].liberar().
- snapshot() -> list[dict]
    [{'numero', 'estado', 'pedido_id', 'refeicao_restante'}]   refeicao_restante: segundos ou None
"""
from __future__ import annotations

import threading

from core.modelos import EstadoMesa, Mesa


class Salao:
    def __init__(self, jogo):
        self.jogo = jogo
        self.lock = threading.Lock()
        self.mesas = [Mesa(numero=i + 1) for i in range(jogo.config.n_mesas)]

    def mesa(self, numero: int) -> Mesa:
        return self.mesas[numero - 1]

    def sentar(self, id_pedido: int) -> int | None:
        raise NotImplementedError

    def transicionar(self, numero: int, de: EstadoMesa, para: EstadoMesa) -> bool:
        raise NotImplementedError

    def snapshot(self) -> list:
        raise NotImplementedError
