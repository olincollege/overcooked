"""Balcão de saída (pratos prontos) e pilha de pratos sujos. Dono: Denis. Ambos com Lock.

BalcaoSaida(jogo)
- colocar(prato)                Chamado pelo Cozinheiro depois de montar.
- pegar(vagas) -> list[Prato]   Tira até 'vagas' pratos, os mais antigos primeiro (bandeja do garçom).
- remover(pedido_id) -> Prato | None   Tira o prato de um pedido cancelado (Supervisor).
- snapshot() -> list[dict]      [{'prato_id', 'pedido_id', 'mesa'}]

PilhaSuja(jogo)
- empilhar(prato)               prato.sujo = True; prato.ciclo += 1; guarda o prato e chama
                                jogo.quadro.criar_lavagem(prato).
- retirar() -> Prato | None     Chamado pelo Cozinheiro na tarefa LAVAR. None se estiver vazia.
                                INSEGURO: confere, sleep(config.atraso_critico), retira
                                (o mesmo prato pode ser lavado duas vezes).
- snapshot() -> int             quantidade de pratos sujos no balcão
"""
from __future__ import annotations

import threading

from core.modelos import Prato


class BalcaoSaida:
    def __init__(self, jogo):
        self.jogo = jogo
        self.lock = threading.Lock()
        self.pratos: list[Prato] = []

    def colocar(self, prato: Prato) -> None:
        raise NotImplementedError

    def pegar(self, vagas: int) -> list:
        raise NotImplementedError

    def remover(self, pedido_id: int) -> Prato | None:
        raise NotImplementedError

    def snapshot(self) -> list:
        raise NotImplementedError


class PilhaSuja:
    def __init__(self, jogo):
        self.jogo = jogo
        self.lock = threading.Lock()
        self.pratos: list[Prato] = []

    def empilhar(self, prato: Prato) -> None:
        raise NotImplementedError

    def retirar(self) -> Prato | None:
        raise NotImplementedError

    def snapshot(self) -> int:
        raise NotImplementedError
