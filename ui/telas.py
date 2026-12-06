"""Máquina de telas (menu, controles, jogando, pausado, falha, resultado). Dono: Gabriel (M5)."""
from core.modelos import Tela

TRANSICOES = {
    Tela.MENU: {Tela.JOGANDO, Tela.CONTROLES},
    Tela.CONTROLES: {Tela.MENU},
    Tela.JOGANDO: {Tela.PAUSADO, Tela.FALHA, Tela.RESULTADO, Tela.MENU},
    Tela.PAUSADO: {Tela.JOGANDO, Tela.MENU},
    Tela.FALHA: {Tela.JOGANDO, Tela.MENU},        # JOGANDO = reinício (novo Jogo)
    Tela.RESULTADO: {Tela.JOGANDO, Tela.MENU},
}


def pode_ir(de: Tela, para: Tela) -> bool:
    return para in TRANSICOES[de]
