
from manim import *


class AddressTableScene(Scene):
    def construct(self):
        # Заголовок
        title = Text(
            "ПРОЦЕССОР И ТАБЛИЦА IDT",
            font="Arial",
            font_size=30
        ).move_to([0, 3.45, 0])

        # -----------------------------
        # 1. ПРОЦЕССОР
        # -----------------------------

        cpu = RoundedRectangle(
            width=2.7,
            height=3.2,
            corner_radius=0.15,
            stroke_color=BLUE_C,
            fill_color="#172B40",
            fill_opacity=1
        ).move_to([-4.85, 0, 0])

        cpu_name = Text(
            "CPU",
            font="Arial",
            font_size=32
        ).move_to([-4.85, 0.85, 0])

        idtr = RoundedRectangle(
            width=2.15,
            height=1.2,
            corner_radius=0.1,
            stroke_color=BLUE_B,
            fill_color="#243B53",
            fill_opacity=1
        ).move_to([-4.85, -0.45, 0])

        idtr_name = Text(
            "IDTR",
            font="Consolas",
            font_size=23
        ).move_to([-4.85, -0.2, 0])

        idtr_value = Text(
            "IDTR.base",
            font="Consolas",
            font_size=16
        ).move_to([-4.85, -0.65, 0])

        # -----------------------------
        # 2. ТАБЛИЦА IDT
        # -----------------------------

        table_title = Text(
            "СТАКАН АДРЕСОВ / IDT",
            font="Arial",
            font_size=23
        ).move_to([-0.4, 2.65, 0])

        rows_info = [
            ("0x0C", "+0x0C0", "#SS"),
            ("0x0D", "+0x0D0", "#GP"),
            ("0x0E", "+0x0E0", "#PF"),
            ("0x0F", "+0x0F0", "Reserved"),
            ("0x10", "+0x100", "#MF"),
        ]

        rows = []

        for i, (vector, offset, name) in enumerate(rows_info):
            y = 1.35 - i * 0.7

            selected = vector == "0x0E"

            rect = RoundedRectangle(
                width=3.8,
                height=0.52,
                corner_radius=0.07,
                stroke_color=ORANGE if selected else GREY_B,
                fill_color="#573522" if selected else "#202B38",
                fill_opacity=1,
                stroke_width=2 if selected else 1
            ).move_to([-0.4, y, 0])

            vector_text = Text(
                vector,
                font="Consolas",
                font_size=18,
                color=ORANGE if selected else WHITE
            ).move_to([-1.85, y, 0])

            offset_text = Text(
                offset,
                font="Consolas",
                font_size=17
            ).move_to([-0.65, y, 0])

            name_text = Text(
                name,
                font="Arial",
                font_size=17
            ).move_to([0.65, y, 0])

            row = VGroup(
                rect,
                vector_text,
                offset_text,
                name_text
            )

            rows.append(row)

        # -----------------------------
        # 3. АДРЕС ОБРАБОТЧИКА
        # -----------------------------

        address_box = RoundedRectangle(
            width=3.4,
            height=2.5,
            corner_radius=0.12,
            stroke_color=GREEN_C,
            fill_color="#17382F",
            fill_opacity=1
        ).move_to([4.55, -0.05, 0])

        address_title = Text(
            "АДРЕС ЗАПИСИ",
            font="Arial",
            font_size=22
        ).move_to([4.55, 0.85, 0])

        formula_1 = Text(
            "IDTR.base + 0x0E x 16",
            font="Consolas",
            font_size=18
        ).move_to([4.55, 0.2, 0])

        formula_2 = Text(
            "= IDTR.base + 0x0E0",
            font="Consolas",
            font_size=18,
            color=GREEN_C
        ).move_to([4.55, -0.3, 0])

        address_note = Text(
            "Дескриптор содержит\nадрес обработчика",
            font="Arial",
            font_size=16
        ).move_to([4.55, -0.95, 0])

        # -----------------------------
        # 4. СТРЕЛКИ
        # -----------------------------

        arrow_to_idt = Arrow(
            start=[-3.48, 0, 0],
            end=[-2.35, -0.05, 0],
            color=ORANGE,
            stroke_width=4,
            buff=0.05
        )

        arrow_to_handler = Arrow(
            start=[1.55, -0.05, 0],
            end=[2.8, -0.05, 0],
            color=GREEN_C,
            stroke_width=4,
            buff=0.05
        )

        # -----------------------------
        # 5. АНИМАЦИЯ
        # -----------------------------

        self.play(Write(title))

        self.play(
            Create(cpu),
            Write(cpu_name),
            Create(idtr),
            FadeIn(idtr_name),
            FadeIn(idtr_value)
        )

        self.play(Write(table_title))

        for row in rows:
            self.play(
                FadeIn(row, shift=RIGHT * 0.3),
                run_time=0.35
            )

        self.play(
            GrowArrow(arrow_to_idt),
            run_time=1
        )

        self.play(
            Indicate(rows[2], color=ORANGE),
            run_time=1.2
        )

        self.play(
            GrowArrow(arrow_to_handler),
            Create(address_box),
            FadeIn(address_title),
            FadeIn(formula_1),
            FadeIn(formula_2),
            FadeIn(address_note),
            run_time=1.5
        )

        self.wait(2)
