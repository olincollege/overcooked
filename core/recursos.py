"""Recursos limitados (fogões, bancadas, pia, mesas, pratos limpos).

CONTRATO
- Recurso(nome, capacidade, seguro, ao_liberar=None)
- tentar() -> bool        Pega uma unidade SEM bloquear. True se conseguiu.
- liberar() -> None       Devolve uma unidade e chama ao_liberar() (avisa o QuadroTarefas).
- em_uso, max_em_uso      Instrumentação: SEMPRE correta, com lock próprio nos dois modos.
- snapshot() -> dict      {'em_uso': int, 'capacidade': int, 'max_em_uso': int}

SEGURO: threading.BoundedSemaphore(capacidade) com acquire(blocking=False).
INSEGURO: sem semáforo (contador sem proteção): tentar() sempre dá True.
"""
from __future__ import annotations

import threading
from typing import Callable


class Recurso:
    def __init__(self, nome: str, capacidade: int, seguro: bool = True,
                 ao_liberar: Callable[[], None] | None = None):
        self.nome = nome
        self.capacidade = capacidade
        self.seguro = seguro
        self.ao_liberar = ao_liberar
        self.em_uso = 0
        self.max_em_uso = 0
        # Semáforo só no modo SEGURO;
        self._sem = threading.BoundedSemaphore(capacidade) if seguro else None
        # Lock da medição: existe nos dois modos.
        self._lock_medicao = threading.Lock()

    def tentar(self) -> bool:
        """Pega uma unidade sem bloquear. No modo INSEGURO sempre dá True."""
        if self._sem is not None and not self._sem.acquire(blocking=False):
            return False
        with self._lock_medicao:  # conta só depois do acquire
            self.em_uso += 1
            self.max_em_uso = max(self.max_em_uso, self.em_uso)
        return True

    def liberar(self) -> None:
        """Devolve uma unidade e avisa o QuadroTarefas."""
        with self._lock_medicao:  # desconta antes do release
            self.em_uso -= 1
        if self._sem is not None:
            self._sem.release()
        if self.ao_liberar is not None:  # fora do lock, para evitar deadlock
            self.ao_liberar()

    def snapshot(self) -> dict:
        with self._lock_medicao:
            return {'em_uso': self.em_uso, 'capacidade': self.capacidade,
                    'max_em_uso': self.max_em_uso}
