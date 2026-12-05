"""Recursos limitados (fogões, bancadas, pia, mesas, pratos limpos). Dono: Gustavo.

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

    def tentar(self) -> bool:
        raise NotImplementedError

    def liberar(self) -> None:
        raise NotImplementedError

    def snapshot(self) -> dict:
        raise NotImplementedError
