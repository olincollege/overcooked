"""Dublês TEMPORÁRIOS (versões simples e seguras, com um lock só). Dono: Gabriel.

Servem para Henrique e Gabriel desenvolverem antes de o Gustavo entregar o marco M1.
Use: Jogo(config, dubles=True). APAGAR este arquivo quando o M1 estiver na main.
"""
from __future__ import annotations

import threading

from config import CATALOGO
from core.recursos import Recurso


class RecursoFalso(Recurso):
    def __init__(self, nome, capacidade, seguro=True, ao_liberar=None):
        super().__init__(nome, capacidade, seguro, ao_liberar)
        self._lock = threading.Lock()

    def tentar(self) -> bool:
        with self._lock:
            if self.em_uso >= self.capacidade:
                return False
            self.em_uso += 1
            self.max_em_uso = max(self.max_em_uso, self.em_uso)
            return True

    def liberar(self) -> None:
        with self._lock:
            self.em_uso -= 1
        if self.ao_liberar:
            self.ao_liberar()

    def snapshot(self) -> dict:
        with self._lock:
            return {'em_uso': self.em_uso, 'capacidade': self.capacidade,
                    'max_em_uso': self.max_em_uso}


class EstoqueFalso:
    def __init__(self, config, seguro, auditoria):
        self.config = config
        self._lock = threading.Lock()
        self.itens = {nome: config.estoque_inicial for nome in CATALOGO}

    def tentar_retirar(self, nome, id_cozinheiro) -> bool:
        with self._lock:
            if self.itens[nome] <= 0:
                return False
            self.itens[nome] -= 1
            return True

    def repor(self, nome, qtd, id_cozinheiro) -> int:
        with self._lock:
            novo = min(self.config.estoque_max, self.itens[nome] + qtd)
            acrescentado = novo - self.itens[nome]
            self.itens[nome] = novo
            return acrescentado

    def snapshot(self) -> dict:
        with self._lock:
            return dict(self.itens)


class PlacarFalso:
    def __init__(self, config, seguro, auditoria):
        self._lock = threading.Lock()
        self.pontos = self.servidos = self.atrasados = self.cancelados = self.erros = 0

    def registrar(self, delta_pontos, tipo, origem) -> None:
        with self._lock:
            self.pontos += delta_pontos
            if tipo == 'servido':
                self.servidos += 1
            else:
                setattr(self, tipo + 's', getattr(self, tipo + 's') + 1)
                self.erros += 1

    def snapshot(self) -> dict:
        with self._lock:
            return {'pontos': self.pontos, 'servidos': self.servidos, 'atrasados': self.atrasados,
                    'cancelados': self.cancelados, 'erros': self.erros}


class AuditoriaFalsa:
    def __init__(self, config):
        self.config = config

    def registrar_retirada(self, *a, **k): pass
    def registrar_reposicao(self, *a, **k): pass
    def registrar_delta(self, *a, **k): pass
    def registrar_execucao(self, *a, **k): pass
    def registrar_lavagem(self, *a, **k): pass
    def registrar_negativo(self, *a, **k): pass

    def relatorio(self, jogo) -> dict:
        return {'estoque_negativos': 0, 'estoque_inconsistencia': 0, 'placar_divergencia': 0,
                'tarefas_duplicadas': 0, 'lavagens_duplicadas': 0, 'violacoes_recursos': {}}
