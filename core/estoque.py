"""Estoque de ingredientes (mutex). Dono: Gustavo.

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

from config import CATALOGO


class Estoque:
    def __init__(self, config, seguro: bool, auditoria):
        self.config = config
        self.seguro = seguro
        self.auditoria = auditoria
        self.itens = {nome: config.estoque_inicial for nome in CATALOGO}
        self.total_inicial = sum(self.itens.values())

    def tentar_retirar(self, nome: str, id_cozinheiro: int) -> bool:
        raise NotImplementedError

    def repor(self, nome: str, qtd: int, id_cozinheiro: int) -> int:
        raise NotImplementedError

    def snapshot(self) -> dict:
        raise NotImplementedError
