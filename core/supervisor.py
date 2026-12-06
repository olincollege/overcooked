"""Supervisor: relógios do salão e fim da partida. Dono: Denis.

CONTRATO do run() (hoje só espera o jogo encerrar; implementar no marco M4)
    a cada 0,25 s (respeitando a pausa):
      - mesa COMENDO com agora >= termina_em: salao.transicionar(n, COMENDO, SUJA)
      - pedido com agora > criado_em + FATOR_PACIENCIA * prazo e mesa ESPERANDO:
            anterior = jogo.quadro.cancelar_pedido(pedido)
            se anterior is not None (ganhou):
                NA_FILA: nada | EM_PREPARO: jogo.recursos['pratos'].liberar()
                PRONTO: prato = jogo.balcao.remover(pedido.id); jogo.sujos.empilhar(prato)
                jogo.placar.registrar(-10, 'cancelado', 'supervisor')
                jogo.salao.transicionar(pedido.mesa, ESPERANDO, LIVRE)
      - fim da partida: o próprio Jogo.terminou() decide (tempo ou erros); o Supervisor só
        avisa a interface pelo snapshot['fim'].
"""
from __future__ import annotations

import threading


class Supervisor(threading.Thread):
    def __init__(self, jogo):
        super().__init__(name='supervisor', daemon=True)
        self.jogo = jogo

    def run(self) -> None:
        # TODO(Denis): substituir pelo laço descrito no docstring.
        while not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.1)
