"""
LZW (Lempel-Ziv-Welch) es un algoritmo de compresión por diccionario que trabaja sobre bytes, por lo que sirve
para cualquier tipo de archivo.

El diccionario empieza con los 256 bytes posibles. El codificador busca la secuencia más larga que ya conoce, escribe
su código y agrega al diccionario esa secuencia más el byte siguiente. Por ejemplo:

    In: "ABABAB"

    Out: [65 66 256 256]        (256 -> "AB", 257 -> "BA", 258 -> "ABA")

A diferencia de WordMap, el diccionario no se guarda: el decodificador lo reconstruye a medida que lee los códigos.

Los códigos empiezan ocupando 9 bits y crecen junto con el diccionario hasta los 16 bits. Al llegar a ese límite
el diccionario deja de crecer.
"""

from ioz import Writer, Reader
from codecz import Codec


# Firma y versión del formato
_MAGIC = b"ABZL\x01"

_MIN_WIDTH = 9
_MAX_WIDTH = 16
_MAX_CODES = 1 << _MAX_WIDTH

# Bytes que ocupa el tamaño original en la cabecera
_SIZE_LEN = 8


class LZW(Codec):
    """
    Compresión LZW con códigos de ancho variable.

    Formato:
        "ABZL" [versión] [tamaño original: 8 bytes] [códigos empaquetados en bits]
    """

    def encode(self, dst: Writer, src: Reader) -> bytes:
        data = src.read()

        out = bytearray(_MAGIC)
        out += len(data).to_bytes(_SIZE_LEN, "little")

        # (código de la secuencia conocida, byte siguiente) -> código
        table: dict[tuple[int, int], int] = {}
        size = 256
        buffer = bits = 0

        def emit(code: int) -> None:
            nonlocal buffer, bits
            buffer |= code << bits
            bits += max(_MIN_WIDTH, (size - 1).bit_length())
            while bits >= 8:
                out.append(buffer & 0xFF)
                buffer >>= 8
                bits -= 8

        if data:
            current = data[0]
            for byte in data[1:]:
                code = table.get((current, byte))
                if code is not None:
                    current = code
                    continue
                emit(current)
                if size < _MAX_CODES:
                    table[current, byte] = size
                    size += 1
                current = byte
            emit(current)

        if bits:
            out.append(buffer)

        b = bytes(out)
        dst.write(b)
        return b

    def decode(self, dst: Writer, src: Reader) -> bytes:
        data = src.read()
        if not data.startswith(_MAGIC):
            raise ValueError("No es un archivo lzw válido")

        start = len(_MAGIC) + _SIZE_LEN
        if len(data) < start:
            raise EOFError("Datos truncados")
        size = int.from_bytes(data[len(_MAGIC):start], "little")

        table = [bytes([i]) for i in range(256)]
        out = bytearray()
        previous = b""
        buffer = bits = 0

        for byte in data[start:]:
            buffer |= byte << bits
            bits += 8

            width = min(_MAX_WIDTH, max(_MIN_WIDTH, len(table).bit_length()))
            if bits < width:
                continue
            code = buffer & ((1 << width) - 1)
            buffer >>= width
            bits -= width

            if code < len(table):
                entry = table[code]
            elif code == len(table) and previous:
                # El código que el codificador acaba de crear y todavía no conocemos
                entry = previous + previous[:1]
            else:
                raise ValueError("Datos corruptos")

            if previous and len(table) < _MAX_CODES:
                table.append(previous + entry[:1])

            out += entry
            previous = entry

        if len(out) != size:
            raise EOFError("Datos truncados o corruptos")

        b = bytes(out)
        dst.write(b)
        return b
