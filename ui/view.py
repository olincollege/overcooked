"""Desenho da interface. Dono: Renan.

CONTRATO: cada função recebe a Surface do pygame e o snapshot (dict descrito em
core/snapshot.py). Nunca ler as estruturas vivas do Jogo. Para desenvolver sem o núcleo,
use core.snapshot.snapshot_exemplo().

Hoje desenhar_hud() só despeja o snapshot em texto, para a interface ter algo na tela.
Substituir por HUD e telas de verdade (seção 8 do documento). As demais funções são stubs.
"""
import pygame

COR_TEXTO = (235, 235, 235)
COR_ALERTA = (255, 120, 120)

_fonte = None


def _fonte_padrao():
    global _fonte
    if _fonte is None:
        _fonte = pygame.font.Font(None, 22)
    return _fonte


def _linhas_do_snapshot(snap):
    """Lista de (texto, cor) com o snapshot em texto simples."""
    linhas = [(f"Tempo {snap['tempo_restante']:5.1f}s   Pontos {snap['pontos']}   "
               f"Erros {snap['erros']}/{snap['limite_erros']}   Modo {snap['modo']}", COR_TEXTO)]
    linhas.append(('Mesas: ' + '  '.join(f"{m['numero']}={m['estado']}" for m in snap['mesas']),
                   COR_TEXTO))
    for p in snap['pedidos']:
        cor = COR_ALERTA if p['atrasado'] else COR_TEXTO
        linhas.append((f"Pedido {p['id']} (mesa {p['mesa']}) {p['status']} "
                       f"prazo {p['prazo_restante']:.0f}s: {', '.join(p['itens'])}", cor))
    for c in snap['cozinheiros']:
        linhas.append((f"Cozinheiro {c['id']}: {c['estado']} {c['tarefa']}", COR_TEXTO))
    for nome, r in snap['recursos'].items():
        cor = COR_ALERTA if r['max_em_uso'] > r['capacidade'] else COR_TEXTO
        linhas.append((f"{nome}: {r['em_uso']}/{r['capacidade']} (pico {r['max_em_uso']})", cor))
    linhas.append(('Estoque: ' + ', '.join(f'{k} {v}' for k, v in snap['estoque'].items()),
                   COR_TEXTO))
    linhas.append((f"Balcao: {len(snap['balcao']['prontos'])} prontos, "
                   f"{snap['balcao']['sujos']} sujos | pratos limpos {snap['pratos_limpos']} | "
                   f"bandeja {len(snap['bandeja'])}", COR_TEXTO))
    if snap['auditoria']:
        for chave, valor in snap['auditoria'].items():
            linhas.append((f'AUDITORIA {chave}: {valor}', COR_ALERTA))
    return linhas


def desenhar_hud(tela, snap):
    fonte = _fonte_padrao()
    y = 8
    for texto, cor in _linhas_do_snapshot(snap):
        tela.blit(fonte.render(texto, True, cor), (10, y))
        y += 22


def desenhar_salao(tela, snap, garcom_rect):
    """Cenário, mesas, balcões, clientes, cozinheiros e garçom. TODO(Renan)."""


def desenhar_menu(tela, opcoes, selecionada):
    """opcoes: lista de textos; selecionada: índice. TODO(Renan)."""


def desenhar_controles(tela):
    """Tabela de teclas (seção 8 do documento). TODO(Renan)."""


def desenhar_pausa(tela, snap):
    """TODO(Renan)."""


def desenhar_falha(tela, snap):
    """TODO(Renan)."""


def desenhar_resultado(tela, snap):
    """TODO(Renan)."""
