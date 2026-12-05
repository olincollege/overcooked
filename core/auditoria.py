"""Auditoria: contadores SEMPRE corretos, nos dois modos.

Cada método usa lock próprio.

CONTRATO (quem chama)
- registrar_retirada(id_cozinheiro, nome, qtd=1)          Estoque.tentar_retirar
- registrar_reposicao(id_cozinheiro, nome, qtd)           Estoque.repor
- registrar_delta(origem, delta_pontos)                   Placar.registrar
- registrar_execucao(tarefa_id)                           Cozinheiro, ao começar uma tarefa
- registrar_lavagem(prato_id, ciclo)                      Cozinheiro, ao lavar um prato
- registrar_negativo()                                    Estoque (INSEGURO), valor abaixo de 0
- relatorio(jogo) -> dict, com as chaves:
    'estoque_negativos'       int   retiradas que deixaram um item abaixo de 0
    'estoque_inconsistencia'  int   |inicial + reposto - retirado - soma(estoque real)|
    'placar_divergencia'      int   |soma dos deltas - placar.pontos|
    'tarefas_duplicadas'      int   tarefas executadas mais de uma vez
    'lavagens_duplicadas'     int   (prato, ciclo) lavados mais de uma vez
    'violacoes_recursos'      dict  {nome: max_em_uso} só dos recursos com max_em_uso > capacidade
"""
from __future__ import annotations

import threading
from collections import Counter

from core.recursos import Recurso


class Auditoria:
    CHAVES_RELATORIO = ('estoque_negativos', 'estoque_inconsistencia', 'placar_divergencia',
                        'tarefas_duplicadas', 'lavagens_duplicadas', 'violacoes_recursos')

    def __init__(self, config):
        self.config = config
        # Lock próprio nos DOIS modos: sem ele, a própria medição teria corrida.
        self._lock = threading.Lock()
        self.retirado_por_cozinheiro: Counter = Counter()
        self.reposto_por_thread: Counter = Counter()
        self.delta_pontos_por_thread: Counter = Counter()
        self.execucoes_por_tarefa: Counter = Counter()   # > 1 = tarefa duplicada
        self.lavagens_por_prato: Counter = Counter()     # chave (prato, ciclo); > 1 = lavagem duplicada
        self.negativos = 0

    # Métodos de registro: cada um só incrementa um contador sob o lock.

    def registrar_retirada(self, id_cozinheiro: int, nome: str, qtd: int = 1) -> None:
        with self._lock:
            self.retirado_por_cozinheiro[id_cozinheiro] += qtd

    def registrar_reposicao(self, id_cozinheiro: int, nome: str, qtd: int) -> None:
        with self._lock:
            self.reposto_por_thread[id_cozinheiro] += qtd

    def registrar_delta(self, origem: str, delta_pontos: int) -> None:
        with self._lock:
            self.delta_pontos_por_thread[origem] += delta_pontos

    def registrar_execucao(self, tarefa_id: int) -> None:
        with self._lock:
            self.execucoes_por_tarefa[tarefa_id] += 1

    def registrar_lavagem(self, prato_id: int, ciclo: int) -> None:
        with self._lock:
            self.lavagens_por_prato[(prato_id, ciclo)] += 1

    def registrar_negativo(self) -> None:
        with self._lock:
            self.negativos += 1

    def relatorio(self, jogo) -> dict:
        """Compara o que a Auditoria contou com o estado real do jogo.
        Tudo zero e violacoes_recursos vazio = execução consistente."""
        # Lê os contadores de uma vez, sob o lock.
        with self._lock:
            retirado = sum(self.retirado_por_cozinheiro.values())
            reposto = sum(self.reposto_por_thread.values())
            soma_deltas = sum(self.delta_pontos_por_thread.values())
            rel = {
                'estoque_negativos': self.negativos,
                'tarefas_duplicadas': sum(1 for n in self.execucoes_por_tarefa.values() if n > 1),
                'lavagens_duplicadas': sum(1 for n in self.lavagens_por_prato.values() if n > 1),
            }

        # Estoque: o esperado (inicial + reposto - retirado) deve bater com o real.
        estoque = getattr(jogo, 'estoque', None)
        if estoque is not None:
            real = sum(estoque.snapshot().values())
            rel['estoque_inconsistencia'] = abs(estoque.total_inicial + reposto - retirado - real)
        else:
            rel['estoque_inconsistencia'] = 0

        # Placar: a soma dos deltas registrados deve bater com os pontos reais.
        placar = getattr(jogo, 'placar', None)
        rel['placar_divergencia'] = abs(soma_deltas - placar.pontos) if placar is not None else 0

        # Recursos: qualquer max_em_uso acima da capacidade é violação.
        rel['violacoes_recursos'] = {
            r.nome: r.max_em_uso for r in _recursos_do_jogo(jogo)
            if r.max_em_uso > r.capacidade
        }
        return {chave: rel[chave] for chave in self.CHAVES_RELATORIO}


def _recursos_do_jogo(jogo) -> list[Recurso]:
    """Acha os Recursos do Jogo (fogoes, bancadas, pia, pratos e as mesas do Salao)."""
    candidatos = list(vars(jogo).values())
    salao = getattr(jogo, 'salao', None)
    if salao is not None:
        candidatos.append(getattr(salao, 'recurso_mesas', None))
    vistos, recursos = set(), []
    for c in candidatos:
        if isinstance(c, Recurso) and id(c) not in vistos:  # evita contar o mesmo duas vezes
            vistos.add(id(c))
            recursos.append(c)
    return recursos
