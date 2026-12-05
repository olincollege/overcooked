"""Pontuação e erros (mutex). Dono: Gustavo.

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

    def registrar(self, delta_pontos: int, tipo: str, origem: str) -> None:
        raise NotImplementedError

    def snapshot(self) -> dict:
        raise NotImplementedError
