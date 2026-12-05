"""Gera PNGs de cor sólida para todos os assets do manifesto, para a interface já rodar.

Uso (da raiz do repositório):  python tools/gerar_placeholders.py
NUNCA sobrescreve um arquivo que já existe (a arte final do Renan está a salvo).
Use --forcar só para recriar placeholders de propósito. Sem dependências além do Python.
"""
import struct
import sys
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from assets.manifesto import ASSETS  # noqa: E402


def escrever_png(caminho: Path, largura: int, altura: int, rgb: tuple) -> None:
    linha = b'\x00' + (bytes(rgb) + b'\xff') * largura
    dados = linha * altura

    def bloco(tipo: bytes, corpo: bytes) -> bytes:
        return (struct.pack('>I', len(corpo)) + tipo + corpo
                + struct.pack('>I', zlib.crc32(tipo + corpo) & 0xFFFFFFFF))

    png = (b'\x89PNG\r\n\x1a\n'
           + bloco(b'IHDR', struct.pack('>IIBBBBB', largura, altura, 8, 6, 0, 0, 0))
           + bloco(b'IDAT', zlib.compress(dados, 9))
           + bloco(b'IEND', b''))
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(png)


def main() -> None:
    forcar = '--forcar' in sys.argv
    criados = pulados = 0
    for nome, (largura, altura, cor) in ASSETS.items():
        destino = RAIZ / 'assets' / nome
        if destino.exists() and not forcar:
            pulados += 1
            continue
        escrever_png(destino, largura, altura, cor)
        criados += 1
    print(f'{criados} criados, {pulados} já existiam (não tocados).')


if __name__ == '__main__':
    main()
