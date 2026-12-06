"""Testes unitários e de concorrência do QuadroTarefas e montar_grafo. Dono: Henrique."""
from __future__ import annotations

import threading
import time
from core.cozinheiro import Cozinheiro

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
    
class _BalcaoMock:
    def __init__(self):
        self.pratos: list[Prato] = []
        self._lock = threading.Lock()

    def colocar(self, prato: Prato) -> None:
        with self._lock:
            self.pratos.append(prato)


class _PilhaSujaMock:
    def __init__(self, pratos: list[Prato]):
        self._pratos = list(pratos)
        self._lock = threading.Lock()

    def retirar(self) -> Prato | None:
        with self._lock:
            return self._pratos.pop() if self._pratos else None


def test_cozinheiro_lavagem_com_mock():
    jogo = Jogo(
        Config(modo=Modo.SEGURO, n_cozinheiros=1, n_pratos=1, n_pias=1, escala_tempo=0.01),
        dubles=True,
    )
    prato_sujo = Prato(id=42, sujo=True)
    jogo.sujos = _PilhaSujaMock([prato_sujo])
    jogo.barreira = None

    # Simula o prato já retirado do estoque de pratos limpos antes de ir para a pia
    assert jogo.recursos['pratos'].tentar()
    jogo.quadro.criar_lavagem(prato_sujo)

    cozinheiro = Cozinheiro(jogo, 0)
    cozinheiro.start()

    limite = time.monotonic() + 3.0
    while prato_sujo.sujo and time.monotonic() < limite:
        time.sleep(0.01)

    jogo.parar.set()
    jogo.quadro.avisar()
    cozinheiro.join(timeout=2.0)

    assert not cozinheiro.is_alive()
    assert prato_sujo.sujo is False
    # Prato foi devolvido à pilha de limpos após a lavagem
    assert jogo.recursos['pratos'].tentar()


def test_marco_m3_tres_cozinheiros_em_paralelo():
    nomes = tuple(list(config.CATALOGO.keys())[:2])
    n_cozinheiros = 3
    n_pedidos = 6
    n_fogoes = 2
    n_bancadas = 2

    jogo = Jogo(
        Config(
            modo=Modo.SEGURO,
            n_cozinheiros=n_cozinheiros,
            n_pratos=n_pedidos,
            n_fogoes=n_fogoes,
            n_bancadas=n_bancadas,
            escala_tempo=0.03,
            estoque_inicial=50,
        ),
        dubles=True,
    )
    balcao_mock = _BalcaoMock()
    jogo.balcao = balcao_mock
    jogo.barreira = threading.Barrier(n_cozinheiros)

    # Instrumenta todos os recursos para medir o uso simultâneo máximo
    lock_stats = threading.Lock()
    em_uso: dict[str, int] = {k: 0 for k in jogo.recursos}
    pico_recurso: dict[str, int] = {k: 0 for k in jogo.recursos}

    for nome, recurso in jogo.recursos.items():
        tentar_orig = recurso.tentar
        liberar_orig = recurso.liberar

        def _make_wrappers(n=nome, t_fn=tentar_orig, l_fn=liberar_orig):
            def tentar_wrap():
                ok = t_fn()
                if ok:
                    with lock_stats:
                        em_uso[n] += 1
                        if em_uso[n] > pico_recurso[n]:
                            pico_recurso[n] = em_uso[n]
                return ok

            def liberar_wrap():
                with lock_stats:
                    em_uso[n] -= 1
                return l_fn()

            return tentar_wrap, liberar_wrap

        recurso.tentar, recurso.liberar = _make_wrappers()

    # Instrumenta escolher() para confirmar que os 3 cozinheiros trabalharam
    tarefas_por_cozinheiro = {i: 0 for i in range(n_cozinheiros)}
    escolher_orig = jogo.quadro.escolher

    def escolher_wrap(cid: int):
        t = escolher_orig(cid)
        if t is not None:
            with lock_stats:
                tarefas_por_cozinheiro[cid] += 1
        return t

    jogo.quadro.escolher = escolher_wrap

    pedidos = [_fazer_pedido(i, nomes) for i in range(1, n_pedidos + 1)]
    for p in pedidos:
        jogo.quadro.novo_pedido(p)

    cozinheiros = [Cozinheiro(jogo, i) for i in range(n_cozinheiros)]
    for c in cozinheiros:
        c.start()

    limite = time.monotonic() + 10.0
    while len(balcao_mock.pratos) < n_pedidos and time.monotonic() < limite:
        time.sleep(0.02)

    jogo.parar.set()
    jogo.quadro.avisar()
    for c in cozinheiros:
        c.join(timeout=2.0)

    # 1. Nenhuma thread vazou e todos os pedidos foram entregues no balcão
    assert all(not c.is_alive() for c in cozinheiros)
    assert len(balcao_mock.pratos) == n_pedidos
    assert all(p.status == StatusPedido.PRONTO for p in pedidos)

    # 2. Nenhum cozinheiro ficou ocioso havendo trabalho pronto
    assert all(qtd > 0 for qtd in tarefas_por_cozinheiro.values()), tarefas_por_cozinheiro

    # 3. Limites de fogões e bancadas nunca foram excedidos (e tudo foi liberado no fim)
    for nome, pico in pico_recurso.items():
        if 'fog' in nome:
            assert pico <= n_fogoes
        elif 'banc' in nome:
            assert pico <= n_bancadas
        if nome != 'pratos':
            assert em_uso[nome] == 0