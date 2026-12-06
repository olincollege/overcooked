"""Teclas -> Comando e movimento do garçom. Dono: Gabriel (marco M5).

CONTRATO
- Reaproveitar do protótipo (legado/controller.py): setas/WASD movem o garçom, F pega, E entrega.
- Em vez de alterar o model, o controller descobre a estação em frente ao garçom (retângulo do
  garçom encostando, com config.MARGEM_INTERACAO, em config.ESTACOES) e envia
  jogo.enviar_comando(Comando(TipoComando.PEGAR | ENTREGAR, alvo)), com alvo
  'balcao_saida', 'balcao_sujos' ou 'mesa:N'.
- P, R, ESC e Q são da interface (telas), não viram Comando para o núcleo.
"""
