"""Estoque de ingredientes (mutex).

CONTRATO
- Estoque(config, seguro, auditoria)   itens começa com config.estoque_inicial de cada ingrediente
- tentar_retirar(nome, id_cozinheiro) -> bool   Tira 1 unidade SEM bloquear; False se não há.
    Registra em auditoria.registrar_retirada(id_cozinheiro, nome) quando retira.
    SEGURO: tudo dentro do lock.
    INSEGURO: confere, time.sleep(config.atraso_critico), itens[nome] -= 1  (estoque negativo);
              chama auditoria.registrar_negativo() se o valor ficou abaixo de 0.
- repor(nome, qtd, id_cozinheiro) -> int   Soma qtd até config.estoque_max; devolve o que foi
    acrescentado e registra em auditoria.registrar_reposicao(id_cozinheiro, nome, acrescentado).
    INSEGURO: atual = itens[nome]; sleep(atraso_critico); itens[nome] = atual + qtd  (atualização perdida).
- snapshot() -> dict[str, int]   {'Pao': 8, ...}
"""
from __future__ import annotations

import contextlib
import threading
import time

from config import CATALOGO


class Estoque:
    def __init__(self, config, seguro: bool, auditoria):
        self.config = config
        self.seguro = seguro
        self.auditoria = auditoria
        self.itens = {nome: config.estoque_inicial for nome in CATALOGO}
        self.total_inicial = sum(self.itens.values())  # usado pela Auditoria
        # Mutex no modo SEGURO; no INSEGURO, nullcontext() não trava nada.
        self._lock = threading.Lock() if seguro else contextlib.nullcontext()

    def tentar_retirar(self, nome: str, id_cozinheiro: int) -> bool:
        """Tira 1 unidade se houver; False se acabou. Registra na Auditoria."""
        with self._lock:
            if self.itens[nome] <= 0:
                return False
            # Janela da corrida: no INSEGURO, várias threads passam pela
            # conferência antes de alguém decrementar, e o estoque fica negativo.
            time.sleep(self.config.atraso_critico)
            self.itens[nome] -= 1
            ficou = self.itens[nome]
        self.auditoria.registrar_retirada(id_cozinheiro, nome)
        if ficou < 0:
            self.auditoria.registrar_negativo()
        return True

    def repor(self, nome: str, qtd: int, id_cozinheiro: int) -> int:
        """Soma até estoque_max e devolve quanto foi acrescentado."""
        with self._lock:
            atual = self.itens[nome]
            acrescentado = max(0, min(qtd, self.config.estoque_max - atual))
            # Janela da corrida: no INSEGURO, uma retirada feita aqui
            # é sobrescrita na escrita (atualização perdida).
            time.sleep(self.config.atraso_critico)
            self.itens[nome] = atual + acrescentado
        self.auditoria.registrar_reposicao(id_cozinheiro, nome, acrescentado)
        return acrescentado

    def snapshot(self) -> dict:
        """Cópia do estoque para o HUD, lida sob o lock."""
        with self._lock:
            return dict(self.itens)
