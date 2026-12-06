"""Thread Cozinheiro. Dono: Henrique."""
from __future__ import annotations

import threading

import config
from core.modelos import (
    EstadoCozinheiro,
    Prato,
    StatusPedido,
    Tarefa,
    TipoTarefa,
)

_ESTADO_POR_TIPO = {
    TipoTarefa.CORTAR: EstadoCozinheiro.CORTANDO,
    TipoTarefa.TOSTAR: EstadoCozinheiro.TOSTANDO,
    TipoTarefa.GRELHAR: EstadoCozinheiro.GRELHANDO,
    TipoTarefa.FRITAR: EstadoCozinheiro.FRITANDO,
    TipoTarefa.MONTAR: EstadoCozinheiro.MONTANDO,
    TipoTarefa.LAVAR: EstadoCozinheiro.LAVANDO,
    TipoTarefa.REPOR: EstadoCozinheiro.REPONDO,
}


class Cozinheiro(threading.Thread):
    def __init__(self, jogo, id_cozinheiro: int):
        super().__init__(name=f'cozinheiro-{id_cozinheiro}', daemon=True)
        self.jogo = jogo
        self.id = id_cozinheiro

    def _esperar_pausa(self) -> None:
        while self.jogo.pausado.is_set() and not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.05)

    def _descrever(self, tarefa: Tarefa) -> str:
        acao = tarefa.tipo.name.lower()
        if tarefa.tipo == TipoTarefa.LAVAR:
            return 'lavar prato'
        if tarefa.tipo == TipoTarefa.REPOR:
            return f'repor {tarefa.ingrediente}'
        if tarefa.tipo == TipoTarefa.MONTAR:
            return f'montar (pedido {tarefa.pedido_id})'
        return f'{acao} {tarefa.ingrediente} (pedido {tarefa.pedido_id})'

    def _executar(self, tarefa: Tarefa) -> None:
        cfg = self.jogo.config
        try:
            self.jogo.estados_cozinheiros[self.id] = _ESTADO_POR_TIPO[tarefa.tipo]
            self.jogo.tarefa_cozinheiros[self.id] = self._descrever(tarefa)
            self.jogo.auditoria.registrar_execucao(tarefa.id)

            if tarefa.tipo == TipoTarefa.LAVAR:
                prato = self.jogo.sujos.retirar()
                self.jogo.parar.wait(cfg.tempo_lavar * cfg.escala_tempo)
                if prato is not None and not self.jogo.parar.is_set():
                    self.jogo.auditoria.registrar_lavagem(prato.id, prato.ciclo)
                    prato.sujo = False
                    self.jogo.recursos['pratos'].liberar()
                return

            if tarefa.tipo == TipoTarefa.REPOR:
                self.jogo.parar.wait(config.DURACAO_REPOR * cfg.escala_tempo)
                if not self.jogo.parar.is_set() and tarefa.ingrediente is not None:
                    self.jogo.estoque.repor(tarefa.ingrediente, cfg.repor_qtd, self.id)
                return

            # Tarefas de preparo ou MONTAR
            self.jogo.parar.wait(tarefa.duracao * cfg.escala_tempo)
            if self.jogo.parar.is_set():
                return

            if tarefa.tipo == TipoTarefa.MONTAR and tarefa.pedido_id is not None:
                pedido = self.jogo.quadro.pedido(tarefa.pedido_id)
                if pedido is not None:
                    prato = Prato(id=pedido.id, pedido_id=pedido.id, mesa=pedido.mesa)
                    if self.jogo.quadro.transicionar(
                        pedido, StatusPedido.EM_PREPARO, StatusPedido.PRONTO
                    ):
                        self.jogo.balcao.colocar(prato)
                    # Se perdeu a corrida (cancelado pelo Supervisor), descarta o prato sem liberar nada.
        finally:
            if tarefa.recurso is not None:
                self.jogo.recursos[tarefa.recurso].liberar()
            self.jogo.quadro.concluir(tarefa)

    def run(self) -> None:
        primeira_volta = True
        while not self.jogo.parar.is_set():
            self._esperar_pausa()
            if self.jogo.parar.is_set():
                break

            if primeira_volta:
                primeira_volta = False
                if self.jogo.barreira is not None:
                    try:
                        self.jogo.barreira.wait()
                    except threading.BrokenBarrierError:
                        return

            tarefa = self.jogo.quadro.escolher(self.id)
            if tarefa is None:
                self.jogo.estados_cozinheiros[self.id] = EstadoCozinheiro.OCIOSO
                self.jogo.tarefa_cozinheiros[self.id] = ''
                self.jogo.quadro.esperar(0.1)
                continue

            self._executar(tarefa)