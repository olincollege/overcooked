"""Testes unitários e de concorrência do QuadroTarefas e montar_grafo. Dono: Henrique."""
from __future__ import annotations

import threading

import config
from core.jogo import Jogo
from core.modelos import (
    Config,
    Modo,
    Pedido,
    Prato,
    StatusPedido,
    StatusTarefa,
    TipoTarefa,
)
from core.quadro import montar_grafo


def _fazer_pedido(pid: int, itens: tuple[str, ...], prazo: float = 30.0, criado_em: float = 0.0) -> Pedido:
    return Pedido(
        id=pid,
        mesa=1,
        itens=itens,
        pontos=10,
        prazo=prazo,
        criado_em=criado_em,
    )


def test_montar_grafo_cadeias_e_montagem():
    nomes = list(config.CATALOGO.keys())[:2]
    pedido = _fazer_pedido(1, tuple(nomes))

    contador = iter(range(1, 1000))
    tarefas = montar_grafo(pedido, lambda: next(contador))

    esperado = sum(len(config.CATALOGO[n].passos) for n in nomes) + 1
    assert len(tarefas) == esperado
    assert all(t.status == StatusTarefa.BLOQUEADA for t in tarefas)

    montar = tarefas[-1]
    assert montar.tipo == TipoTarefa.MONTAR
    assert montar.recurso is None
    assert montar.duracao == config.DURACAO_MONTAGEM
    assert montar.pendentes == len(nomes)
    assert montar.retira_estoque is False

    # Confere que cada cadeia começa com pendentes=0 e retira_estoque=True
    raizes = [t for t in tarefas if t.pendentes == 0]
    assert len(raizes) == len(nomes)
    assert all(t.retira_estoque is True for t in raizes)

    # Todas as cadeias convergem para MONTAR
    apontam_montar = [t for t in tarefas if montar.id in t.dependentes]
    assert len(apontam_montar) == len(nomes)


def test_reservar_pratos_ordem_chegada_e_limite():
    ing = next(iter(config.CATALOGO.keys()))
    jogo = Jogo(Config(n_pratos=1), dubles=True)

    p1 = _fazer_pedido(1, (ing,))
    p2 = _fazer_pedido(2, (ing,))
    jogo.quadro.novo_pedido(p1)
    jogo.quadro.novo_pedido(p2)

    assert p1.status == StatusPedido.NA_FILA
    assert p2.status == StatusPedido.NA_FILA
    assert jogo.quadro.snapshot()['tarefas_prontas'] == 0

    jogo.quadro.reservar_pratos()

    # Só havia 1 prato: p1 entra em preparo e p2 permanece na fila
    assert p1.status == StatusPedido.EM_PREPARO
    assert p2.status == StatusPedido.NA_FILA
    assert jogo.quadro.snapshot()['tarefas_prontas'] == 1


def test_concluir_desbloqueia_dependentes_ate_montar():
    ing = next(iter(config.CATALOGO.keys()))
    jogo = Jogo(Config(n_pratos=2, n_fogoes=4, n_bancadas=4), dubles=True)

    p1 = _fazer_pedido(1, (ing,))
    jogo.quadro.novo_pedido(p1)

    executadas = []
    while True:
        t = jogo.quadro.escolher(0)
        if t is None:
            break
        executadas.append(t.tipo)
        if t.recurso is not None:
            jogo.recursos[t.recurso].liberar()
        jogo.quadro.concluir(t)

    esperados = [passo.tipo for passo in config.CATALOGO[ing].passos] + [TipoTarefa.MONTAR]
    assert executadas == esperados


def test_prioridade_lavar_antes_de_preparo():
    ing = next(iter(config.CATALOGO.keys()))
    jogo = Jogo(Config(n_pratos=2, n_pias=1, n_fogoes=2, n_bancadas=2), dubles=True)

    jogo.quadro.novo_pedido(_fazer_pedido(1, (ing,)))
    jogo.quadro.criar_lavagem(Prato(id=99, sujo=True))

    primeira = jogo.quadro.escolher(0)
    assert primeira is not None
    assert primeira.tipo == TipoTarefa.LAVAR
    jogo.recursos['pia'].liberar()
    jogo.quadro.concluir(primeira)


def test_cancelar_pedido_e_transicao_unica():
    ing = next(iter(config.CATALOGO.keys()))
    jogo = Jogo(Config(n_pratos=2), dubles=True)

    p1 = _fazer_pedido(1, (ing,))
    jogo.quadro.novo_pedido(p1)
    jogo.quadro.reservar_pratos()

    anterior = jogo.quadro.cancelar_pedido(p1)
    assert anterior == StatusPedido.EM_PREPARO
    assert p1.status == StatusPedido.CANCELADO

    # Segundo cancelamento ou transição após cancelar deve falhar
    assert jogo.quadro.cancelar_pedido(p1) is None
    assert jogo.quadro.transicionar(p1, StatusPedido.EM_PREPARO, StatusPedido.PRONTO) is False


def test_escolher_seguro_sem_duplicacao_concorrente():
    ing = next(iter(config.CATALOGO.keys()))
    n_pedidos = 20
    jogo = Jogo(
        Config(modo=Modo.SEGURO, n_pratos=n_pedidos, n_fogoes=20, n_bancadas=20, estoque_inicial=100),
        dubles=True,
    )

    for i in range(1, n_pedidos + 1):
        jogo.quadro.novo_pedido(_fazer_pedido(i, (ing,)))

    escolhidas: list[int] = []
    lock = threading.Lock()
    barreira = threading.Barrier(8)

    def trabalhador(cid: int):
        barreira.wait()
        while True:
            t = jogo.quadro.escolher(cid)
            if t is None:
                break
            with lock:
                escolhidas.append(t.id)
            if t.recurso is not None:
                jogo.recursos[t.recurso].liberar()
            jogo.quadro.concluir(t)

    threads = [threading.Thread(target=trabalhador, args=(i,)) for i in range(8)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    # Nenhuma tarefa pode ter sido executada mais de uma vez no modo SEGURO
    assert len(escolhidas) == len(set(escolhidas))
    assert len(escolhidas) > 0