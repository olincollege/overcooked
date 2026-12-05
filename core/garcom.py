"""Ações do garçom, a thread que as aplica e o garçom automático da demo. Dono: Denis.

CONTRATO
- calcular_pontos(pedido, agora) -> (delta_pontos, tipo)     (função pura)
    No prazo: round(pontos * (1 + 0.5 * tempo_que_sobrou / prazo)), tipo 'servido'.
    Atrasado (agora > criado_em + prazo): pontos // 2, tipo 'atrasado'.
- aplicar(jogo, comando) -> str      Aplica UMA ação do garçom e devolve uma mensagem curta para o HUD.
    PEGAR 'balcao_saida': balcao.pegar(vagas livres da bandeja) -> jogo.bandeja
    PEGAR 'mesa:N' (mesa SUJA): se há vaga, salao.transicionar(N, SUJA, LIVRE), prato sujo -> bandeja
    ENTREGAR 'mesa:N': prato PRONTO da bandeja com prato.mesa == N e mesa ESPERANDO:
        quadro.transicionar(pedido, PRONTO, SERVIDO); se ganhou: calcular_pontos -> placar.registrar,
        salao.transicionar(N, ESPERANDO, COMENDO) e grava termina_em = agora + sorteio em
        config.tempo_comer * escala_tempo
    ENTREGAR 'balcao_sujos': todos os pratos sujos da bandeja -> sujos.empilhar
    Outros tipos de comando (PAUSAR, REINICIAR, SAIR_MENU) são da interface: ignorar aqui.
    A bandeja (jogo.bandeja) só é alterada por esta função, chamada por UMA thread por vez.
- ProcessadorComandos(jogo)  thread: lê jogo.comandos (queue.Queue) com timeout e chama aplicar.
- GarcomAuto(jogo)           thread só da demo (config.garcom_auto): faz o papel do garçom em
                             laço, montando Comandos e chamando aplicar.
"""
from __future__ import annotations

import threading

from core.modelos import Comando, Pedido


def calcular_pontos(pedido: Pedido, agora: float) -> tuple[int, str]:
    raise NotImplementedError


def aplicar(jogo, comando: Comando) -> str:
    raise NotImplementedError


class ProcessadorComandos(threading.Thread):
    def __init__(self, jogo):
        super().__init__(name='processador-comandos', daemon=True)
        self.jogo = jogo

    def run(self) -> None:
        # TODO: ler jogo.comandos.get(timeout=0.1) e chamar aplicar(jogo, cmd).
        while not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.1)


class GarcomAuto(threading.Thread):
    def __init__(self, jogo):
        super().__init__(name='garcom-auto', daemon=True)
        self.jogo = jogo

    def run(self) -> None:
        # TODO: laço do garçom automático.
        while not self.jogo.parar.is_set():
            self.jogo.parar.wait(0.1)
