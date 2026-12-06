"""Pontuação e erros (mutex).

CONTRATO
- Placar(config, seguro, auditoria)
- registrar(delta_pontos, tipo, origem) -> None
    tipo (ver TIPOS_PLACAR): 'servido' (no prazo), 'atrasado' (entregue atrasado, +1 erro),
    'cancelado' (cliente desistiu, +1 erro). Atualiza pontos e o contador do tipo.
    Chama auditoria.registrar_delta(origem, delta_pontos). origem = nome da thread.
    SEGURO: dentro do lock.
    INSEGURO: p = pontos; time.sleep(config.atraso_critico); pontos = p + delta_pontos.
- Atributos legíveis (Jogo.terminou() lê erros): pontos, servidos, atrasados, cancelados, erros.
- snapshot() -> dict   {'pontos', 'servidos', 'atrasados', 'cancelados', 'erros'}
"""
from __future__ import annotations

import contextlib
import threading
import time

# tipo -> (atributo do contador, conta como erro?)
_TIPOS = {
    'servido': ('servidos', False),
    'atrasado': ('atrasados', True),
    'cancelado': ('cancelados', True),
}


class Placar:
    def __init__(self, config, seguro: bool, auditoria):
        self.config = config
        self.seguro = seguro
        self.auditoria = auditoria
        self.pontos = 0
        self.servidos = 0
        self.atrasados = 0
        self.cancelados = 0
        self.erros = 0
        # Mutex no modo SEGURO; no INSEGURO, nullcontext() não trava nada.
        self._lock = threading.Lock() if seguro else contextlib.nullcontext()

    def registrar(self, delta_pontos: int, tipo: str, origem: str) -> None:
        """Soma os pontos, conta o tipo e o erro, e registra na Auditoria."""
        if tipo not in _TIPOS:
            raise ValueError(f'tipo de placar inválido: {tipo!r}')
        contador, e_erro = _TIPOS[tipo]
        with self._lock:
            # Janela da corrida: no INSEGURO, outra thread pode escrever
            # entre a leitura e a escrita, e um delta se perde.
            p = self.pontos
            time.sleep(self.config.atraso_critico)
            self.pontos = p + delta_pontos
            setattr(self, contador, getattr(self, contador) + 1)
            if e_erro:
                self.erros += 1
        self.auditoria.registrar_delta(origem, delta_pontos)  # a Auditoria tem lock próprio

    def snapshot(self) -> dict:
        """Cópia do placar para o HUD, lida sob o lock."""
        with self._lock:
            return {'pontos': self.pontos, 'servidos': self.servidos,
                    'atrasados': self.atrasados, 'cancelados': self.cancelados,
                    'erros': self.erros}
