"""Marco M1: Recurso, Estoque, Placar e Auditoria no modo SEGURO sob muitas threads."""
import random
import threading
import time
from types import SimpleNamespace

import pytest

from config import CATALOGO
from core.auditoria import Auditoria
from core.estoque import Estoque
from core.placar import Placar
from core.recursos import Recurso

N_THREADS = 16


def _config(**extra):
    """Config mínima para os testes (sem depender do Config completo)."""
    base = dict(estoque_inicial=10, estoque_max=20, atraso_critico=0.001)
    base.update(extra)
    return SimpleNamespace(**base)


def _rodar_juntas(alvo, n=N_THREADS):
    """Dispara n threads ao mesmo tempo e espera todas terminarem."""
    barreira = threading.Barrier(n)  # todas começam juntas: força a disputa

    def corpo(i):
        barreira.wait()
        alvo(i)

    threads = [threading.Thread(target=corpo, args=(i,), name=f't{i}') for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
        assert not t.is_alive(), 'thread travou'  # detecta deadlock


#semáforo

def test_recurso_nunca_excede_capacidade():
    """16 threads disputam 2 fogões: nunca mais de 2 em uso ao mesmo tempo."""
    avisos = []
    fogoes = Recurso('fogoes', 2, seguro=True, ao_liberar=lambda: avisos.append(1))
    usos = [0] * N_THREADS

    def cozinheiro(i):
        for _ in range(50):
            if fogoes.tentar():
                try:
                    usos[i] += 1
                    time.sleep(0.0005)
                finally:
                    fogoes.liberar()

    _rodar_juntas(cozinheiro)
    snap = fogoes.snapshot()
    assert snap['max_em_uso'] <= 2
    assert snap['em_uso'] == 0                
    assert len(avisos) == sum(usos) > 0        


def test_recurso_tentar_nao_bloqueia_quando_cheio():
    """Com o recurso cheio, tentar() devolve False na hora, sem travar."""
    pia = Recurso('pia', 1, seguro=True)
    assert pia.tentar() is True
    assert pia.tentar() is False
    pia.liberar()
    assert pia.tentar() is True


def test_recurso_bounded_acusa_liberacao_a_mais():
    """BoundedSemaphore: liberar sem ter pegado gera ValueError."""
    pratos = Recurso('pratos', 6, seguro=True)
    with pytest.raises(ValueError):
        pratos.liberar()


# Estoque: mutex

def test_estoque_nunca_negativo_e_consistente():
    """Retiradas e reposições simultâneas: estoque nunca negativo e a conta fecha."""
    config = _config(estoque_inicial=3)  
    aud = Auditoria(config)
    estoque = Estoque(config, seguro=True, auditoria=aud)
    menor_visto = []

    def cozinheiro(i):
        rnd = random.Random(i)
        for _ in range(40):
            nome = rnd.choice(list(CATALOGO))
            if rnd.random() < 0.8:
                estoque.tentar_retirar(nome, i)
            else:
                estoque.repor(nome, 6, i)
            menor_visto.append(min(estoque.snapshot().values()))

    _rodar_juntas(cozinheiro)
    assert min(menor_visto) >= 0
    assert all(0 <= v <= config.estoque_max for v in estoque.snapshot().values())
    rel = aud.relatorio(SimpleNamespace(estoque=estoque))
    assert rel['estoque_negativos'] == 0
    assert rel['estoque_inconsistencia'] == 0  


def test_estoque_repor_respeita_maximo():
    """repor() não passa de estoque_max e devolve só o que acrescentou."""
    config = _config(estoque_inicial=18)
    estoque = Estoque(config, seguro=True, auditoria=Auditoria(config))
    nome = next(iter(CATALOGO))
    assert estoque.repor(nome, 6, 0) == 2
    assert estoque.repor(nome, 6, 0) == 0
    assert estoque.snapshot()[nome] == 20


#Placar: mutex 

def test_placar_igual_a_soma_dos_deltas():
    """Registros simultâneos: pontos e contadores batem com o esperado."""
    config = _config()
    aud = Auditoria(config)
    placar = Placar(config, seguro=True, auditoria=aud)
    esperado = {'pontos': 0, 'servido': 0, 'atrasado': 0, 'cancelado': 0}
    lock = threading.Lock()

    def thread(i):
        rnd = random.Random(i)
        for _ in range(30):
            tipo = rnd.choice(['servido', 'atrasado', 'cancelado'])
            delta = -10 if tipo == 'cancelado' else rnd.randint(5, 40)
            placar.registrar(delta, tipo, f't{i}')
            with lock:
                esperado['pontos'] += delta
                esperado[tipo] += 1

    _rodar_juntas(thread)
    snap = placar.snapshot()
    assert snap['pontos'] == esperado['pontos']
    assert snap['servidos'] == esperado['servido']
    assert snap['atrasados'] == esperado['atrasado']
    assert snap['cancelados'] == esperado['cancelado']
    assert snap['erros'] == esperado['atrasado'] + esperado['cancelado']
    assert aud.relatorio(SimpleNamespace(placar=placar))['placar_divergencia'] == 0


def test_placar_tipo_invalido():
    """Tipo desconhecido gera ValueError."""
    config = _config()
    placar = Placar(config, seguro=True, auditoria=Auditoria(config))
    with pytest.raises(ValueError):
        placar.registrar(10, 'bonus', 't0')


#Auditoria 

def test_auditoria_detecta_duplicatas_e_violacoes():
    """A Auditoria acusa tarefa duplicada, lavagem duplicada e recurso acima do limite."""
    aud = Auditoria(_config())
    aud.registrar_execucao(1)
    aud.registrar_execucao(1)          
    aud.registrar_execucao(2)
    aud.registrar_lavagem(3, 0)
    aud.registrar_lavagem(3, 0)       
    aud.registrar_lavagem(3, 1)
    fogoes = Recurso('fogoes', 2, seguro=False) 
    for _ in range(3):
        fogoes.tentar()
    rel = aud.relatorio(SimpleNamespace(fogoes=fogoes))
    assert rel['tarefas_duplicadas'] == 1
    assert rel['lavagens_duplicadas'] == 1
    assert rel['violacoes_recursos'] == {'fogoes': 3}
    assert tuple(rel) == Auditoria.CHAVES_RELATORIO


def test_relatorio_seguro_tudo_zerado():
    """Simula um jogo no modo SEGURO: o relatório final sai todo zerado."""
    config = _config()
    aud = Auditoria(config)
    jogo = SimpleNamespace(  
        estoque=Estoque(config, True, aud),
        placar=Placar(config, True, aud),
        fogoes=Recurso('fogoes', 2, True),
        bancadas=Recurso('bancadas', 2, True),
        pia=Recurso('pia', 1, True),
        salao=SimpleNamespace(recurso_mesas=Recurso('mesas', 5, True)),
    )
    recursos = [jogo.fogoes, jogo.bancadas, jogo.pia, jogo.salao.recurso_mesas]

    def cozinheiro(i):
        rnd = random.Random(i)
        for n in range(25):
            r = rnd.choice(recursos)
            if r.tentar():
                try:
                    aud.registrar_execucao(i * 1000 + n)  # id único por tarefa
                    if jogo.estoque.tentar_retirar(rnd.choice(list(CATALOGO)), i):
                        jogo.placar.registrar(5, 'servido', f't{i}')
                finally:
                    r.liberar()

    _rodar_juntas(cozinheiro)
    rel = aud.relatorio(jogo)
    assert rel == {'estoque_negativos': 0, 'estoque_inconsistencia': 0,
                   'placar_divergencia': 0, 'tarefas_duplicadas': 0,
                   'lavagens_duplicadas': 0, 'violacoes_recursos': {}}
