"""Auditoria: contadores SEMPRE corretos, nos dois modos. Dono: Gustavo.

Cada método usa lock próprio (ou contadores por thread somados no fim). Sem isso a própria
medição teria corrida e a demonstração perderia o sentido.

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


class Auditoria:
    CHAVES_RELATORIO = ('estoque_negativos', 'estoque_inconsistencia', 'placar_divergencia',
                        'tarefas_duplicadas', 'lavagens_duplicadas', 'violacoes_recursos')

    def __init__(self, config):
        self.config = config

    def registrar_retirada(self, id_cozinheiro: int, nome: str, qtd: int = 1) -> None:
        raise NotImplementedError

    def registrar_reposicao(self, id_cozinheiro: int, nome: str, qtd: int) -> None:
        raise NotImplementedError

    def registrar_delta(self, origem: str, delta_pontos: int) -> None:
        raise NotImplementedError

    def registrar_execucao(self, tarefa_id: int) -> None:
        raise NotImplementedError

    def registrar_lavagem(self, prato_id: int, ciclo: int) -> None:
        raise NotImplementedError

    def registrar_negativo(self) -> None:
        raise NotImplementedError

    def relatorio(self, jogo) -> dict:
        raise NotImplementedError
