"""Formato do Jogo.snapshot() e um exemplo com dados falsos. Dono: Gabriel.

A interface (Renan: view.py, Gabriel: telas) lê SOMENTE o dicionário do snapshot, nunca as
estruturas vivas. Enquanto o núcleo não está pronto, use snapshot_exemplo().

Formato (estados e status vão como texto, o .name do enum):
  tempo_restante    float   segundos de partida que faltam
  modo              str     'SEGURO' ou 'INSEGURO'
  pontos, erros, limite_erros, servidos, atrasados, cancelados   int
  mesas             list    [{'numero', 'estado', 'pedido_id', 'refeicao_restante'}]
  pedidos           list    [{'id', 'mesa', 'itens', 'status', 'prazo_restante',
                              'paciencia_restante', 'atrasado'}]
  tarefas_prontas   int     tarefas PRONTAS esperando cozinheiro
  cozinheiros       list    [{'id', 'estado', 'tarefa'}]   tarefa: texto curto, '' se ocioso
  recursos          dict    {'fogoes'|'bancadas'|'pia'|'mesas'|'pratos':
                              {'em_uso', 'capacidade', 'max_em_uso'}}
  estoque           dict    {'Pao': 8, ...}
  balcao            dict    {'prontos': [{'prato_id', 'pedido_id', 'mesa'}], 'sujos': int}
  pratos_limpos     int     capacidade - em_uso de recursos['pratos']
  bandeja           list    [{'prato_id', 'sujo', 'mesa'}]   o que o garçom carrega
  auditoria         dict | None   relatório de Auditoria; None no modo SEGURO
  pausado           bool
  fim               str | None    None, 'TEMPO' ou 'ERROS'
"""
from __future__ import annotations

CHAVES_SNAPSHOT = (
    'tempo_restante', 'modo', 'pontos', 'erros', 'limite_erros', 'servidos', 'atrasados',
    'cancelados', 'mesas', 'pedidos', 'tarefas_prontas', 'cozinheiros', 'recursos',
    'estoque', 'balcao', 'pratos_limpos', 'bandeja', 'auditoria', 'pausado', 'fim',
)


def snapshot_exemplo(modo: str = 'SEGURO') -> dict:
    """Snapshot falso, mas com todos os campos e valores plausíveis."""
    auditoria = None
    if modo == 'INSEGURO':
        auditoria = {
            'estoque_negativos': 3, 'estoque_inconsistencia': 5, 'placar_divergencia': 20,
            'tarefas_duplicadas': 2, 'lavagens_duplicadas': 1,
            'violacoes_recursos': {'fogoes': 3},
        }
    return {
        'tempo_restante': 187.4, 'modo': modo,
        'pontos': 85, 'erros': 1, 'limite_erros': 5,
        'servidos': 3, 'atrasados': 1, 'cancelados': 0,
        'mesas': [
            {'numero': 1, 'estado': 'COMENDO', 'pedido_id': 4, 'refeicao_restante': 6.5},
            {'numero': 2, 'estado': 'ESPERANDO', 'pedido_id': 7, 'refeicao_restante': None},
            {'numero': 3, 'estado': 'SUJA', 'pedido_id': None, 'refeicao_restante': None},
            {'numero': 4, 'estado': 'ESPERANDO', 'pedido_id': 8, 'refeicao_restante': None},
            {'numero': 5, 'estado': 'LIVRE', 'pedido_id': None, 'refeicao_restante': None},
        ],
        'pedidos': [
            {'id': 7, 'mesa': 2, 'itens': ['Pao', 'Carne', 'Queijo'], 'status': 'EM_PREPARO',
             'prazo_restante': 32.0, 'paciencia_restante': 77.0, 'atrasado': False},
            {'id': 8, 'mesa': 4, 'itens': ['Alface', 'Tomate'], 'status': 'NA_FILA',
             'prazo_restante': 38.5, 'paciencia_restante': 53.5, 'atrasado': False},
        ],
        'tarefas_prontas': 2,
        'cozinheiros': [
            {'id': 0, 'estado': 'CORTANDO', 'tarefa': 'cortar Queijo (pedido 7)'},
            {'id': 1, 'estado': 'GRELHANDO', 'tarefa': 'grelhar Carne (pedido 7)'},
            {'id': 2, 'estado': 'OCIOSO', 'tarefa': ''},
        ],
        'recursos': {
            'fogoes': {'em_uso': 1, 'capacidade': 2, 'max_em_uso': 2},
            'bancadas': {'em_uso': 1, 'capacidade': 2, 'max_em_uso': 2},
            'pia': {'em_uso': 0, 'capacidade': 1, 'max_em_uso': 1},
            'mesas': {'em_uso': 4, 'capacidade': 5, 'max_em_uso': 5},
            'pratos': {'em_uso': 4, 'capacidade': 6, 'max_em_uso': 5},
        },
        'estoque': {'Pao': 8, 'Carne': 3, 'Queijo': 9, 'Alface': 10, 'Tomate': 0, 'Batata': 6},
        'balcao': {'prontos': [{'prato_id': 2, 'pedido_id': 6, 'mesa': 3}], 'sujos': 1},
        'pratos_limpos': 2,
        'bandeja': [{'prato_id': 5, 'sujo': True, 'mesa': 1}],
        'auditoria': auditoria, 'pausado': False, 'fim': None,
    }
