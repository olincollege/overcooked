"""Thread Cozinheiro. Dono: Henrique.

CONTRATO do run() (hoje só espera até o jogo encerrar; implementar no marco M3)
    enquanto não jogo.parar:
        respeitar a pausa (jogo.pausado)
        na 1a volta, se jogo.barreira existe: jogo.barreira.wait()
        tarefa = jogo.quadro.escolher(id)
        se None: estado OCIOSO; jogo.quadro.esperar(0.1); continuar
        senão: executar
    executar(tarefa):
        jogo.estados_cozinheiros[id] = estado do tipo (CORTANDO, TOSTANDO, ...)
        jogo.tarefa_cozinheiros[id]  = texto curto para o HUD, ex.: 'cortar Pao (pedido 3)'
        jogo.auditoria.registrar_execucao(tarefa.id)
        dormir tarefa.duracao * config.escala_tempo   (LAVAR: config.tempo_lavar; REPOR: DURACAO_REPOR)
        MONTAR: cria o Prato (prato.mesa = pedido.mesa), transicionar(pedido, EM_PREPARO, PRONTO);
                se ganhou, balcao.colocar(prato); se perdeu, descarta o prato sem liberar nada
        LAVAR:  prato = jogo.sujos.retirar(); lava; auditoria.registrar_lavagem(prato.id, prato.ciclo);
                prato.sujo = False; jogo.recursos['pratos'].liberar()
        REPOR:  jogo.estoque.repor(ingrediente, config.repor_qtd, id)
        finally: jogo.recursos[tarefa.recurso].liberar() (se a tarefa tinha recurso)
        jogo.quadro.concluir(tarefa)
"""
from __future__ import annotations

import threading


class Cozinheiro(threading.Thread):
    def __init__(self, jogo, id_cozinheiro: int):
        super().__init__(name=f'cozinheiro-{id_cozinheiro}', daemon=True)
        self.jogo = jogo
        self.id = id_cozinheiro

    def run(self) -> None:
        # TODO(Henrique): substituir pelo laço descrito no docstring.
        while not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.1)
