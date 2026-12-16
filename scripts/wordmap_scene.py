"""
Animación del algoritmo WordMap (compresión por diccionario de palabras).

Renderizar (calidad media):
    manim -pqm wordmap_scene.py WordMapAnimation

Calidad alta:
    manim -pqh wordmap_scene.py WordMapAnimation
"""

import sys
from collections import Counter
from pathlib import Path

from manim import *

# La animación usa el códec real, así no se desactualiza respecto del formato
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from codecz import WordMap
from codecz.word_map import _TOKEN, _WORD
from ioz import Bytes

TEXT = "Anna amaria a Anna Maria."

PALETTE = [BLUE, GREEN, ORANGE, PINK, TEAL, PURPLE_B, RED_B, GOLD]


def show(tok: str) -> str:
    """Hace visibles los espacios."""
    return "␣" if tok.isspace() else tok


class WordMapAnimation(Scene):
    def construct(self):
        tokens = _TOKEN.findall(TEXT)

        # ------------------------------------------------------------------
        # 1. Título e entrada
        # ------------------------------------------------------------------
        title = Text("WordMap: compresión por diccionario", font_size=36)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        input_text = Text(f'In: "{TEXT}"', font_size=34)
        input_text.move_to(UP * 1.5)
        self.play(FadeIn(input_text, shift=UP * 0.3))
        self.wait(1)

        # ------------------------------------------------------------------
        # 2. Tokenización
        # ------------------------------------------------------------------
        regex_label = Text(
            r"Tokens:  \w+  |  \s+  |  [^\w\s]",
            font_size=22,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.25)

        cells = VGroup()
        for t in tokens:
            label = Text(show(t), font_size=30)
            rect = SurroundingRectangle(label, color=GREY, buff=0.12, corner_radius=0.08)
            cells.add(VGroup(rect, label))
        cells.arrange(RIGHT, buff=0.08)
        if cells.width > 12.5:
            cells.scale_to_fit_width(12.5)
        cells.move_to(UP * 2.0)

        self.play(
            FadeOut(input_text, shift=UP * 0.3),
            FadeIn(regex_label),
            LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in cells], lag_ratio=0.12),
            run_time=2,
        )
        self.wait(0.5)

        # ------------------------------------------------------------------
        # 3. Espacio implícito
        # ------------------------------------------------------------------
        omitted = [
            k for k in range(1, len(tokens) - 1)
            if len(WordMap._omit_spaces(tokens[k - 1:k + 2])) == 2
        ]

        status = Text("El espacio entre dos palabras no se guarda",
                      font_size=24, color=RED_B)
        status.move_to(RIGHT * 2 + UP * 0.5)

        if omitted:
            self.play(FadeIn(status),
                      *[cells[k][0].animate.set_color(RED_B) for k in omitted])
            self.wait(1)
            self.play(*[FadeOut(cells[k], shift=DOWN * 0.4) for k in omitted])

            cells = VGroup(*[c for k, c in enumerate(cells) if k not in omitted])
            self.play(cells.animate.arrange(RIGHT, buff=0.08).move_to(UP * 2.0))
            self.wait(0.5)

        tokens = WordMap._omit_spaces(tokens)

        # ------------------------------------------------------------------
        # 4. Diccionario ordenado por frecuencia
        # ------------------------------------------------------------------
        counts = Counter(tokens)
        ids = {w: i for i, (w, _) in enumerate(counts.most_common())}

        dict_title = Text("Diccionario", font_size=28, color=YELLOW)
        dict_title.move_to(LEFT * 5 + UP * 0.6)

        new_status = Text("Primero se cuenta cuántas veces aparece cada token",
                          font_size=24, color=GREEN).move_to(status)
        self.play(FadeIn(dict_title), Transform(status, new_status))

        def row_point(x: float, pos: int):
            return RIGHT * x + DOWN * (0.05 + 0.55 * pos)

        words: dict[str, VGroup] = {}  # token -> (texto, cantidad)
        seen: Counter[str] = Counter()

        for tok, cell in zip(tokens, cells):
            seen[tok] += 1
            color = PALETTE[ids[tok] % len(PALETTE)]
            count = Text(f"×{seen[tok]}", font_size=22, color=GREY_B)

            if tok not in words:
                pos = len(words)
                label = Text(f'"{show(tok)}"', font_size=26)
                label.move_to(row_point(-4.9, pos), aligned_edge=LEFT)
                count.move_to(row_point(-3.25, pos), aligned_edge=LEFT)
                words[tok] = VGroup(label, count)
                self.play(
                    TransformFromCopy(cell[1], label),
                    FadeIn(count),
                    cell[0].animate.set_color(color),
                    run_time=0.6,
                )
            else:
                count.move_to(words[tok][1], aligned_edge=LEFT)
                self.play(
                    Transform(words[tok][1], count),
                    Indicate(words[tok][0], color=YELLOW),
                    cell[0].animate.set_color(color),
                    run_time=0.6,
                )

        new_status = Text("Se ordena por frecuencia y se numera",
                          font_size=24, color=GREEN).move_to(status)
        self.play(Transform(status, new_status))
        self.play(*[row.animate.set_y(row_point(0, ids[w])[1])
                    for w, row in words.items()])

        rows: list[VGroup] = []
        numbers: list[VGroup] = []
        for w, i in ids.items():
            number = VGroup(
                Text(str(i), font_size=26, color=PALETTE[i % len(PALETTE)]).move_to(row_point(-5.8, i)),
                Text("→", font_size=26).move_to(row_point(-5.35, i)),
            )
            numbers.append(number)
            rows.append(VGroup(*number, *words[w]))
        self.play(LaggedStart(*[FadeIn(n) for n in numbers], lag_ratio=0.15))
        self.wait(0.5)

        # ------------------------------------------------------------------
        # 5. Salida
        # ------------------------------------------------------------------
        out_title = Text("Salida (índices)", font_size=28, color=YELLOW)
        out_title.move_to(RIGHT * 1.5 + DOWN * 1.5)
        new_status = Text("Cada token se reemplaza por su índice",
                          font_size=24, color=ORANGE).move_to(status)
        self.play(FadeIn(out_title), Transform(status, new_status))

        box_size = 0.65
        out_origin = LEFT * 2.2 + DOWN * 2.5  # centro de la primera caja

        index_labels: list[Text] = []
        out_boxes: list[VGroup] = []

        for k, (tok, cell) in enumerate(zip(tokens, cells)):
            i = ids[tok]
            color = PALETTE[i % len(PALETTE)]

            # índice debajo del token
            idx = Text(str(i), font_size=28, color=color)
            idx.move_to([cell.get_x(), cells.get_bottom()[1] - 0.45, 0])
            index_labels.append(idx)

            # caja en la salida
            box = VGroup(
                Square(side_length=box_size, color=color),
                Text(str(i), font_size=26, color=color),
            )
            box.move_to(out_origin + RIGHT * (box_size + 0.08) * k)
            out_boxes.append(box)

            self.play(
                Indicate(rows[i], color=YELLOW, scale_factor=1.15),
                TransformFromCopy(rows[i][0], idx),
                run_time=0.6,
            )
            self.play(TransformFromCopy(idx, box), run_time=0.5)

        self.play(FadeOut(status))
        self.wait(0.5)

        # Resultado completo
        arr = [ids[t] for t in tokens]
        result = Text(f"{arr}", font_size=26, color=YELLOW)
        result.next_to(VGroup(*out_boxes), RIGHT, buff=0.4)
        self.play(Write(result))
        self.wait(1.5)

        # ------------------------------------------------------------------
        # 6. Decodificación
        # ------------------------------------------------------------------
        self.play(
            FadeOut(cells),
            FadeOut(VGroup(*index_labels)),
            FadeOut(regex_label),
            FadeOut(result),
        )

        dec_title = Text("Decodificación: reemplazar cada índice por su palabra",
                         font_size=26, color=GREY_B)
        dec_title.next_to(title, DOWN, buff=0.3)
        self.play(
            FadeIn(dec_title),
            VGroup(*out_boxes).animate.move_to(RIGHT * 1.2 + UP * 1.4),
            out_title.animate.move_to(RIGHT * 1.2 + UP * 2.1),
        )

        anchor = LEFT * 1.8 + DOWN * 0.8
        decoded = Text("", font_size=32)
        decoded.move_to(anchor, aligned_edge=LEFT)
        inverse = {v: k for k, v in ids.items()}
        parts: list[str] = []

        space_note = Text("Dos palabras seguidas → se repone el espacio ␣",
                          font_size=24, color=RED_B)
        space_note.move_to(RIGHT * 1.2 + UP * 0.2)
        after_word = False

        for k, i in enumerate(arr):
            word = inverse[i]
            is_word = _WORD.match(word) is not None
            if after_word and is_word:
                parts.append("␣")
                self.play(FadeIn(space_note), run_time=0.4)
                self.play(Indicate(space_note, color=YELLOW, scale_factor=1.1), run_time=0.4)
            after_word = is_word

            parts.append(show(word))
            new_decoded = Text("".join(parts), font_size=32)
            new_decoded.move_to(anchor, aligned_edge=LEFT)
            self.play(
                Indicate(out_boxes[k], color=YELLOW),
                Indicate(rows[i], color=YELLOW, scale_factor=1.15),
                Transform(decoded, new_decoded),
                run_time=0.6,
            )

        final_text = Text(f'Out: "{TEXT}"', font_size=32, color=GREEN)
        final_text.move_to(anchor, aligned_edge=LEFT)
        self.play(Transform(decoded, final_text))
        self.wait(1.5)

        # ------------------------------------------------------------------
        # 7. ¿Realmente comprimió?
        # ------------------------------------------------------------------
        self.play(*[FadeOut(m) for m in self.mobjects if m is not title])

        original = len(TEXT.encode("utf-8"))
        encoded = len(WordMap().encode(Bytes(), Bytes(TEXT.encode("utf-8"))))

        s1 = Text(f"Original:    {original} bytes", font_size=34)
        s2 = Text(f"Codificado: {encoded} bytes (firma + diccionario + índices)", font_size=34,
                  color=RED_B if encoded >= original else GREEN)
        VGroup(s1, s2).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.6)

        note = Text(
            "Hay que guardar el diccionario junto con los índices,\n"
            "así que con textos cortos o con pocas repeticiones\n"
            "el resultado puede ser más grande que la entrada.",
            font_size=26,
            color=GREY_B,
            line_spacing=0.9,
        ).next_to(VGroup(s1, s2), DOWN, buff=0.7)

        self.play(FadeIn(s1, shift=UP * 0.2))
        self.play(FadeIn(s2, shift=UP * 0.2))
        self.wait(0.5)
        self.play(Write(note))
        self.wait(3)
