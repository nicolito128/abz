"""
Animación del algoritmo LZW (compresión por diccionario de secuencias).

Renderizar (calidad media):
    manim -pqm lzw_scene.py LZWAnimation

Calidad alta:
    manim -pqh lzw_scene.py LZWAnimation
"""

import sys
from pathlib import Path

from manim import *

# La animación calcula los tamaños con el códec real
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from codecz import LZW
from ioz import Bytes

TEXT = "ABABABA"

PALETTE = [BLUE, GREEN, ORANGE, PINK, TEAL, PURPLE_B, RED_B, GOLD]


def encoded_size(text: str) -> int:
    return len(LZW().encode(Bytes(), Bytes(text.encode("utf-8"))))


def row_point(x: float, pos: int):
    """Posición de una columna 'x' en la fila 'pos' del diccionario."""
    return RIGHT * x + DOWN * (0.05 + 0.5 * pos)


def dict_row(code: int, seq: str, pos: int, color) -> VGroup:
    return VGroup(
        Text(str(code), font_size=24, color=color).move_to(row_point(-5.8, pos)),
        Text("→", font_size=24).move_to(row_point(-5.2, pos)),
        Text(f'"{seq}"', font_size=24).move_to(row_point(-4.7, pos), aligned_edge=LEFT),
    )


def status_text(text: str, color) -> Text:
    return Text(text, font_size=24, color=color).move_to(RIGHT * 2 + UP * 0.5)


class LZWAnimation(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Título y entrada
        # ------------------------------------------------------------------
        title = Text("LZW: el diccionario se arma sobre la marcha", font_size=36)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        cells = VGroup()
        for char in TEXT:
            label = Text(char, font_size=30)
            rect = Square(side_length=0.6, color=GREY)
            cells.add(VGroup(rect, label.move_to(rect)))
        cells.arrange(RIGHT, buff=0.08).move_to(UP * 1.8)

        subtitle = Text(
            "El diccionario empieza con los 256 bytes posibles (códigos 0 a 255)",
            font_size=22,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.25)

        self.play(FadeIn(subtitle),
                  LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in cells], lag_ratio=0.12))

        dict_title = Text("Diccionario", font_size=28, color=YELLOW)
        dict_title.move_to(LEFT * 5 + UP * 0.6)

        rows: dict[str, VGroup] = {}
        codes: dict[str, int] = {}

        initial = list(dict.fromkeys(TEXT))
        for pos, char in enumerate(initial):
            codes[char] = ord(char)
            rows[char] = dict_row(ord(char), char, pos, GREY_B)

        self.play(FadeIn(dict_title), *[FadeIn(row) for row in rows.values()])
        self.wait(0.5)

        # ------------------------------------------------------------------
        # 2. Codificación
        # ------------------------------------------------------------------
        out_title = Text("Salida (códigos)", font_size=28, color=YELLOW)
        out_title.move_to(RIGHT * 1.5 + DOWN * 1.5)
        status = status_text("Se busca la secuencia más larga ya conocida", GREY_B)
        self.play(FadeIn(out_title), FadeIn(status))

        box_size = 0.8
        out_origin = LEFT * 2.0 + DOWN * 2.5  # centro de la primera caja
        output: list[int] = []
        out_boxes: list[VGroup] = []

        def window(start: int, end: int, color) -> SurroundingRectangle:
            return SurroundingRectangle(cells[start:end], color=color, buff=0.06)

        start = 0
        while start < len(TEXT):
            end = start + 1
            hl = window(start, end, YELLOW)
            self.play(Create(hl), run_time=0.4)

            while end < len(TEXT) and TEXT[start:end + 1] in codes:
                end += 1
                self.play(Transform(hl, window(start, end, YELLOW)), run_time=0.4)

            current = TEXT[start:end]
            code = codes[current]
            color = PALETTE[len(output) % len(PALETTE)]

            new_status = status_text(f'"{current}" es conocida → se emite {code}', ORANGE)
            self.play(Transform(status, new_status),
                      Indicate(rows[current], color=YELLOW, scale_factor=1.15))

            box = VGroup(
                Square(side_length=box_size, color=color),
                Text(str(code), font_size=26, color=color),
            )
            box.move_to(out_origin + RIGHT * (box_size + 0.1) * len(output))
            self.play(TransformFromCopy(rows[current][0], box))
            output.append(code)
            out_boxes.append(box)

            if end < len(TEXT):
                entry = TEXT[start:end + 1]
                codes[entry] = 256 + len(codes) - len(initial)
                rows[entry] = dict_row(codes[entry], entry, len(rows), color)

                new_status = status_text(
                    f'"{entry}" es nueva → se agrega con el código {codes[entry]}', GREEN)
                self.play(Transform(status, new_status),
                          Transform(hl, window(start, end + 1, GREEN)))
                self.play(FadeIn(rows[entry], shift=RIGHT * 0.3))
                self.wait(0.5)

            self.play(FadeOut(hl), run_time=0.3)
            start = end

        result = Text(f"{output}", font_size=26, color=YELLOW)
        result.next_to(VGroup(*out_boxes), RIGHT, buff=0.4)
        self.play(FadeOut(status), Write(result))
        self.wait(1.5)

        # ------------------------------------------------------------------
        # 3. Decodificación
        # ------------------------------------------------------------------
        learned = [seq for seq in rows if seq not in initial]
        dec_title = Text("Decodificación: solo se reciben los códigos",
                         font_size=24, color=GREY_B)
        dec_title.next_to(title, DOWN, buff=0.25)

        self.play(
            FadeOut(cells),
            FadeOut(result),
            FadeOut(subtitle),
            *[FadeOut(rows.pop(seq)) for seq in learned],
        )
        self.play(
            FadeIn(dec_title),
            VGroup(*out_boxes).animate.move_to(RIGHT * 1.2 + UP * 1.6),
            out_title.animate.move_to(RIGHT * 1.2 + UP * 2.3),
        )

        table = {ord(char): char for char in initial}
        anchor = LEFT * 2.0 + DOWN * 1.0
        decoded = Text("", font_size=32).move_to(anchor, aligned_edge=LEFT)
        status = status_text("", GREY_B)
        previous = ""
        text = ""

        for k, code in enumerate(output):
            self.play(Indicate(out_boxes[k], color=YELLOW))

            if code in table:
                entry = table[code]
                new_status = status_text(f'{code} es "{entry}"', ORANGE)
            else:
                entry = previous + previous[0]
                new_status = status_text(
                    f'{code} todavía no existe → anterior + su 1.ª letra: "{entry}"', RED_B)
            self.play(Transform(status, new_status))
            if code not in table:
                self.wait(2)

            if previous:
                seq = previous + entry[0]
                new_code = 256 + len(table) - len(initial)
                table[new_code] = seq
                rows[seq] = dict_row(new_code, seq, len(rows), PALETTE[(k - 1) % len(PALETTE)])
                self.play(FadeIn(rows[seq], shift=RIGHT * 0.3))

            text += entry
            new_decoded = Text(text, font_size=32).move_to(anchor, aligned_edge=LEFT)
            self.play(Transform(decoded, new_decoded))
            previous = entry

        final_text = Text(f'Out: "{text}"', font_size=32, color=GREEN)
        final_text.move_to(anchor, aligned_edge=LEFT)
        self.play(Transform(decoded, final_text))
        self.wait(1.5)

        # ------------------------------------------------------------------
        # 4. ¿Realmente comprimió?
        # ------------------------------------------------------------------
        self.play(*[FadeOut(m) for m in self.mobjects if m is not title])

        lines = VGroup()
        for label, sample in ((f'"{TEXT}"', TEXT), (f'"{TEXT}" × 100', TEXT * 100)):
            original = len(sample.encode("utf-8"))
            encoded = encoded_size(sample)
            lines.add(Text(f"{label}:  {original} bytes → {encoded} bytes", font_size=32,
                           color=RED_B if encoded >= original else GREEN))
        lines.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.6)

        note = Text(
            "El diccionario no se guarda, pero la cabecera sí:\n"
            "LZW conviene cuando la entrada es larga\n"
            "y tiene secuencias que se repiten.",
            font_size=26,
            color=GREY_B,
            line_spacing=0.9,
        ).next_to(lines, DOWN, buff=0.7)

        for line in lines:
            self.play(FadeIn(line, shift=UP * 0.2))
        self.wait(0.5)
        self.play(Write(note))
        self.wait(3)
