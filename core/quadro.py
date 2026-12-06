"""Quadro de tarefas: o monitor (Condition) da cozinha. Dono: Henrique."""
from __future__ import annotations

import threading
import time
from typing import Callable

import config
from core.modelos import (
    Modo,
    Pedido,
    StatusPedido,
    StatusTarefa,
    Tarefa,
    TipoTarefa,
)


def montar_grafo(pedido: Pedido, proximo_id: Callable[[], int]) -> list[Tarefa]:
    """Cria a cadeia de tarefas por ingrediente + tarefa MONTAR final (função pura)."""
    tarefas: list[Tarefa] = []
    ultimas_das_cadeias: list[Tarefa] = []

    for nome_ing in pedido.itens:
        ing = config.CATALOGO[nome_ing]
        anterior: Tarefa | None = None
        for idx, passo in enumerate(ing.passos):
            t = Tarefa(
                id=proximo_id(),
                pedido_id=pedido.id,
                tipo=passo.tipo,
                ingrediente=nome_ing,
                duracao=passo.duracao,
                recurso=passo.recurso,
                pendentes=0 if idx == 0 else 1,
                dependentes=[],
                status=StatusTarefa.BLOQUEADA,
                retira_estoque=(idx == 0),
            )
            if anterior is not None:
                anterior.dependentes.append(t.id)
            tarefas.append(t)
            anterior = t
        if anterior is not None:
            ultimas_das_cadeias.append(anterior)

    montar = Tarefa(
        id=proximo_id(),
        pedido_id=pedido.id,
        tipo=TipoTarefa.MONTAR,
        ingrediente=None,
        duracao=config.DURACAO_MONTAGEM,
        recurso=None,
        pendentes=len(ultimas_das_cadeias),
        dependentes=[],
        status=StatusTarefa.BLOQUEADA,
        retira_estoque=False,
    )
    for ultima in ultimas_das_cadeias:
        ultima.dependentes.append(montar.id)
    tarefas.append(montar)
    return tarefas


class QuadroTarefas:
    def __init__(self, jogo):
        # NÃO acessar jogo.recursos, jogo.estoque etc. aqui (o Jogo cria o quadro antes).
        self.jogo = jogo
        self._lock = threading.RLock()
        self._cond = threading.Condition(self._lock)
        self._ultimo_tarefa_id = 0
        self._pedidos: dict[int, Pedido] = {}
        self._ordem_pedidos: list[int] = []
        self._tarefas: dict[int, Tarefa] = {}
        self._tarefas_por_pedido: dict[int, list[int]] = {}
        self._reposicoes_ativas: set[str] = set()

    def _proximo_id_tarefa(self) -> int:
        self._ultimo_tarefa_id += 1
        return self._ultimo_tarefa_id

    def novo_pedido(self, pedido: Pedido) -> None:
        with self._cond:
            self._pedidos[pedido.id] = pedido
            self._ordem_pedidos.append(pedido.id)
            tarefas = montar_grafo(pedido, self._proximo_id_tarefa)
            ids = []
            for t in tarefas:
                self._tarefas[t.id] = t
                ids.append(t.id)
            self._tarefas_por_pedido[pedido.id] = ids
            self._cond.notify_all()

    def reservar_pratos(self) -> None:
        with self._cond:
            alterou = False
            for pid in self._ordem_pedidos:
                ped = self._pedidos[pid]
                if ped.status != StatusPedido.NA_FILA:
                    continue
                if not self.jogo.recursos['pratos'].tentar():
                    break
                ped.status = StatusPedido.EM_PREPARO
                for tid in self._tarefas_por_pedido.get(pid, []):
                    t = self._tarefas[tid]
                    if t.pendentes == 0 and t.status == StatusTarefa.BLOQUEADA:
                        t.status = StatusTarefa.PRONTA
                alterou = True
            if alterou:
                self._cond.notify_all()

    def criar_lavagem(self, prato) -> None:
        with self._cond:
            t = Tarefa(
                id=self._proximo_id_tarefa(),
                pedido_id=None,
                tipo=TipoTarefa.LAVAR,
                ingrediente=None,
                duracao=self.jogo.config.tempo_lavar,
                recurso='pia',
                pendentes=0,
                dependentes=[],
                status=StatusTarefa.PRONTA,
                retira_estoque=False,
            )
            self._tarefas[t.id] = t
            self._cond.notify_all()

    def _verificar_reposicoes(self) -> None:
        """Cria tarefas REPOR para ingredientes abaixo de LIMITE_REPOSICAO (se ainda não houver)."""
        estoque_atual = self.jogo.estoque.snapshot()
        with self._cond:
            for nome, qtd in estoque_atual.items():
                if qtd < config.LIMITE_REPOSICAO and nome not in self._reposicoes_ativas:
                    t = Tarefa(
                        id=self._proximo_id_tarefa(),
                        pedido_id=None,
                        tipo=TipoTarefa.REPOR,
                        ingrediente=nome,
                        duracao=config.DURACAO_REPOR,
                        recurso=None,
                        pendentes=0,
                        dependentes=[],
                        status=StatusTarefa.PRONTA,
                        retira_estoque=False,
                    )
                    self._tarefas[t.id] = t
                    self._reposicoes_ativas.add(nome)

    def _chave_prioridade(self, tarefa: Tarefa) -> tuple:
        """Ordem de prioridade das tarefas (seção 4.6): LAVAR -> REPOR -> MONTAR -> preparo por prazo."""
        if tarefa.tipo == TipoTarefa.LAVAR:
            return (0, tarefa.id)
        if tarefa.tipo == TipoTarefa.REPOR:
            return (1, tarefa.id)
        if tarefa.tipo == TipoTarefa.MONTAR:
            ped = self._pedidos.get(tarefa.pedido_id)
            prazo_fim = (ped.criado_em + ped.prazo) if ped else float('inf')
            return (2, prazo_fim, tarefa.id)
        ped = self._pedidos.get(tarefa.pedido_id)
        prazo_fim = (ped.criado_em + ped.prazo) if ped else float('inf')
        return (3, prazo_fim, tarefa.id)

    def escolher(self, id_cozinheiro: int) -> Tarefa | None:
        self.reservar_pratos()
        self._verificar_reposicoes()

        seguro = self.jogo.config.modo == Modo.SEGURO

        if seguro:
            with self._cond:
                candidatas = [
                    t for t in self._tarefas.values()
                    if t.status == StatusTarefa.PRONTA
                ]
                candidatas.sort(key=self._chave_prioridade)
                for t in candidatas:
                    if t.recurso is not None and not self.jogo.recursos[t.recurso].tentar():
                        continue
                    if t.retira_estoque:
                        if not self.jogo.estoque.tentar_retirar(t.ingrediente, id_cozinheiro):
                            if t.recurso is not None:
                                self.jogo.recursos[t.recurso].liberar()
                            continue
                    if self.transicionar(t, StatusTarefa.PRONTA, StatusTarefa.EM_EXECUCAO):
                        return t
                return None

        # Modo INSEGURO: lê PRONTA, dorme atraso_critico e marca EM_EXECUCAO sem conferir.
        with self._cond:
            candidatas = [
                t for t in self._tarefas.values()
                if t.status == StatusTarefa.PRONTA
            ]
            candidatas.sort(key=self._chave_prioridade)

        for t in candidatas:
            if t.recurso is not None and not self.jogo.recursos[t.recurso].tentar():
                continue
            if t.retira_estoque:
                if not self.jogo.estoque.tentar_retirar(t.ingrediente, id_cozinheiro):
                    if t.recurso is not None:
                        self.jogo.recursos[t.recurso].liberar()
                    continue
            time.sleep(self.jogo.config.atraso_critico)
            t.status = StatusTarefa.EM_EXECUCAO
            return t
        return None

    def concluir(self, tarefa: Tarefa) -> None:
        with self._cond:
            tarefa.status = StatusTarefa.CONCLUIDA
            if tarefa.tipo == TipoTarefa.REPOR and tarefa.ingrediente is not None:
                self._reposicoes_ativas.discard(tarefa.ingrediente)
            for dep_id in tarefa.dependentes:
                dep = self._tarefas.get(dep_id)
                if dep is not None and dep.status == StatusTarefa.BLOQUEADA:
                    dep.pendentes -= 1
                    if dep.pendentes <= 0:
                        dep.status = StatusTarefa.PRONTA
            self._cond.notify_all()

    def transicionar(self, obj, de, para) -> bool:
        with self._cond:
            if obj.status == de:
                obj.status = para
                self._cond.notify_all()
                return True
            return False

    def cancelar_pedido(self, pedido: Pedido) -> StatusPedido | None:
        with self._cond:
            if pedido.status not in (
                StatusPedido.NA_FILA,
                StatusPedido.EM_PREPARO,
                StatusPedido.PRONTO,
            ):
                return None
            anterior = pedido.status
            pedido.status = StatusPedido.CANCELADO
            for tid in self._tarefas_por_pedido.get(pedido.id, []):
                t = self._tarefas[tid]
                if t.status in (StatusTarefa.BLOQUEADA, StatusTarefa.PRONTA):
                    t.status = StatusTarefa.CANCELADA
            self._cond.notify_all()
            return anterior

    def avisar(self) -> None:
        with self._cond:
            self._cond.notify_all()

    def esperar(self, timeout: float) -> None:
        with self._cond:
            self._cond.wait(timeout=timeout)

    def pedido(self, id_pedido: int) -> Pedido | None:
        with self._cond:
            return self._pedidos.get(id_pedido)

    def snapshot(self) -> dict:
        agora = self.jogo.agora()
        with self._cond:
            pedidos_snap = []
            for pid in self._ordem_pedidos:
                p = self._pedidos[pid]
                prazo_fim = p.criado_em + p.prazo
                paciencia_fim = p.criado_em + config.FATOR_PACIENCIA * p.prazo
                pedidos_snap.append({
                    'id': p.id,
                    'mesa': p.mesa,
                    'itens': list(p.itens),
                    'status': p.status.name,
                    'prazo_restante': max(0.0, prazo_fim - agora),
                    'paciencia_restante': max(0.0, paciencia_fim - agora),
                    'atrasado': agora > prazo_fim,
                })
            tarefas_prontas = sum(
                1 for t in self._tarefas.values() if t.status == StatusTarefa.PRONTA
            )
            return {'pedidos': pedidos_snap, 'tarefas_prontas': tarefas_prontas}