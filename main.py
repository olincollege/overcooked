"""Ponto de entrada. Dono: Gabriel.

Sprint 0: abre a janela e mostra o snapshot de exemplo. Será substituído pela máquina de
telas (ui/telas.py) no marco M5. Rodar da raiz do repositório: python main.py
(ESC ou Q fecham.)
"""
import pygame

from config import FPS, JANELA
from core.snapshot import snapshot_exemplo
from ui import view


def main():
    pygame.init()
    tela = pygame.display.set_mode(JANELA)
    pygame.display.set_caption('Restaurante Express Concorrente')
    relogio = pygame.time.Clock()
    snap = snapshot_exemplo('INSEGURO')
    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_q):
                rodando = False
        tela.fill((30, 30, 36))
        view.desenhar_hud(tela, snap)
        pygame.display.flip()
        relogio.tick(FPS)
    pygame.quit()


if __name__ == '__main__':
    main()
