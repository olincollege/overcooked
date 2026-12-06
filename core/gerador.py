"""Geração contínua de clientes e pedidos. Dono: Denis.

CONTRATO
- sortear_pedido(rng, id_pedido, mesa, agora) -> Pedido      (função pura, testável sem threads)
    Sorteia um modelo de config.MODELOS_PEDIDO pela 'chance'; junta os 'obrigatorios' com de
    extras_min a extras_max itens de 'extras' (sem repetir). pontos = soma dos valores dos
    ingredientes + VALOR_MONTAGEM. prazo = PRAZO_BASE + FATOR_PRAZO * soma das durações dos passos
    + DURACAO_MONTAGEM. Status NA_FILA. rng é um random.Random (usar jogo.rng).
- GeradorClientes(jogo)  thread. Hoje só espera o jogo encerrar; implementar no marco M4:
    repetir:
        esperar um intervalo sorteado em config.intervalo_clientes * escala_tempo
            (dificuldade progressiva: -10% a cada 30 s de jogo, mínimo 4 s * escala_tempo)
        id = jogo.proximo_id_pedido()
        mesa = jogo.salao.sentar(id)          # None: cliente vai embora, sem penalidade
        se mesa: jogo.quadro.novo_pedido(sortear_pedido(jogo.rng, id, mesa, jogo.agora()))
"""
from __future__ import annotations

import random
import threading

from core.modelos import Pedido


def sortear_pedido(rng: random.Random, id_pedido: int, mesa: int, agora: float) -> Pedido:
    raise NotImplementedError


class GeradorClientes(threading.Thread):
    def __init__(self, jogo):
        super().__init__(name='gerador-clientes', daemon=True)
        self.jogo = jogo

    def run(self) -> None:
        # TODO(Denis): substituir pelo laço descrito no docstring.
        while not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.1)
