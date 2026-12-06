"""Testes dos contratos da Sprint 0. Rodam sem pygame. Dono: Gabriel.

Cada dono acrescenta os testes dos próprios módulos em tests/test_<modulo>.py.
"""
import threading
import time
from contextlib import ExitStack
from unittest import mock

import config
from core.balcoes import BalcaoSaida, PilhaSuja
from core.auditoria import Auditoria
from core.dubles import RecursoFalso
from core.estoque import Estoque
from core.jogo import Jogo
from core.modelos import NOMES_RECURSOS, Config, Modo, config_demo
from core.placar import Placar
from core.quadro import QuadroTarefas
from core.recursos import Recurso
from core.salao import Salao
from core.snapshot import CHAVES_SNAPSHOT, snapshot_exemplo


def test_config_padrao_bate_com_o_documento():
    c = Config()
    assert (c.n_cozinheiros, c.n_fogoes, c.n_bancadas, c.n_pias) == (3, 2, 2, 1)
    assert (c.n_mesas, c.n_pratos, c.limite_erros) == (5, 6, 5)
    assert c.modo == Modo.SEGURO


def test_catalogo_e_modelos_de_pedido_sao_coerentes():
    assert abs(sum(m['chance'] for m in config.MODELOS_PEDIDO) - 1.0) < 1e-9
    for m in config.MODELOS_PEDIDO:
        for nome in m['obrigatorios'] + m['extras']:
            assert nome in config.CATALOGO
        assert len(m['extras']) >= m['extras_max']
    for ing in config.CATALOGO.values():
        for passo in ing.passos:
            assert passo.recurso in NOMES_RECURSOS


def test_layout_provisorio_cabe_na_janela():
    largura, altura = config.JANELA
    for nome, (x, y, w, h) in config.ESTACOES.items():
        assert x >= 0 and y >= 0 and x + w <= largura and y + h <= altura, nome
    mesas = [n for n in config.ESTACOES if n.startswith('mesa:')]
    assert len(mesas) == Config().n_mesas


def test_snapshot_exemplo_tem_todas_as_chaves():
    for modo in ('SEGURO', 'INSEGURO'):
        assert set(snapshot_exemplo(modo)) == set(CHAVES_SNAPSHOT)
    assert snapshot_exemplo('SEGURO')['auditoria'] is None
    assert set(snapshot_exemplo('INSEGURO')['auditoria']) == set(Auditoria.CHAVES_RELATORIO)


def test_jogo_snapshot_monta_as_chaves_do_formato():
    ex = snapshot_exemplo('INSEGURO')
    patches = [
        mock.patch.object(Placar, 'snapshot', return_value={
            'pontos': 1, 'servidos': 0, 'atrasados': 0, 'cancelados': 0, 'erros': 0}),
        mock.patch.object(Recurso, 'snapshot',
                          return_value={'em_uso': 1, 'capacidade': 6, 'max_em_uso': 1}),
        mock.patch.object(Estoque, 'snapshot', return_value=ex['estoque']),
        mock.patch.object(Salao, 'snapshot', return_value=ex['mesas']),
        mock.patch.object(QuadroTarefas, 'snapshot',
                          return_value={'pedidos': ex['pedidos'], 'tarefas_prontas': 2}),
        mock.patch.object(BalcaoSaida, 'snapshot', return_value=ex['balcao']['prontos']),
        mock.patch.object(PilhaSuja, 'snapshot', return_value=1),
        mock.patch.object(Auditoria, 'relatorio', return_value=ex['auditoria']),
    ]
    with ExitStack() as pilha:
        for p in patches:
            pilha.enter_context(p)
        snap = Jogo(Config(modo=Modo.INSEGURO)).snapshot()
    assert set(snap) == set(CHAVES_SNAPSHOT)
    assert snap['pratos_limpos'] == 5


def test_jogo_inicia_e_encerra_sem_deixar_threads():
    antes = threading.active_count()
    jogo = Jogo(Config(), dubles=True)
    jogo.iniciar()
    assert threading.active_count() - antes == 3 + 3      # 3 cozinheiros + gerador, supervisor, comandos
    jogo.encerrar()
    assert threading.active_count() == antes


def test_perfil_de_demonstracao_cria_garcom_auto_e_barreira():
    jogo = Jogo(config_demo(Modo.INSEGURO), dubles=True)
    assert jogo.barreira is not None and jogo.barreira.parties == 8
    antes = threading.active_count()
    jogo.iniciar()
    assert threading.active_count() - antes == 8 + 4      # 8 cozinheiros + 3 fixas + garçom auto
    jogo.encerrar()
    assert threading.active_count() == antes


def test_relogio_da_partida_desconta_a_pausa():
    jogo = Jogo(Config(), dubles=True)
    jogo.iniciar()
    time.sleep(0.2)
    jogo.pausar()
    time.sleep(0.3)
    jogo.continuar()
    jogo.encerrar()
    assert 0.15 < jogo.agora() < 0.45        # ~0,2 s jogados, os 0,3 s pausados não contam


def test_recurso_falso_respeita_o_limite():
    avisos = []
    r = RecursoFalso('fogoes', 2, True, lambda: avisos.append(1))
    assert [r.tentar(), r.tentar(), r.tentar()] == [True, True, False]
    r.liberar()
    assert r.tentar() is True
    assert r.snapshot() == {'em_uso': 2, 'capacidade': 2, 'max_em_uso': 2}
    assert len(avisos) == 1
