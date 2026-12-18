from manim import *

# Единый однотонный фон. Никаких фоновых прямоугольников и FadeIn/FadeOut.
BG = "#000000"
WHITE = "#E5E7EB"
MUTED = "#AAB7C4"
BLUE = "#60A5FA"
ORANGE = "#F59E0B"
GREEN = "#4ADE80"
RED = "#F87171"
PURPLE = "#A78BFA"


def outline_panel(title, lines, center, width, height, color=BLUE,
                  title_size=16, body_size=12):
    """Прозрачная панель: фон остаётся тем же, что и фон всего кадра."""
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.10,
        stroke_color=color,
        stroke_width=2,
        fill_opacity=0,
    ).move_to(center)

    heading = Text(
        title,
        font="Arial",
        font_size=title_size,
        color=WHITE,
        weight=BOLD,
    ).move_to(box.get_top() + DOWN * 0.27)

    body = VGroup(*[
        Text(line, font="Consolas", font_size=body_size, color=WHITE)
        for line in lines
    ]).arrange(DOWN, aligned_edge=ORIGIN, buff=0.08)

    body.move_to(box.get_center() + DOWN * 0.15)
    return VGroup(box, heading, body)


def show_panel(scene, panel, speed=0.28):
    box, heading, body = panel
    scene.play(Create(box), run_time=speed)
    scene.play(Write(heading), run_time=speed)
    if len(body):
        scene.play(
            LaggedStart(*[Write(line) for line in body], lag_ratio=0.12),
            run_time=speed + 0.08,
        )


def idt_row(vector, offset, meaning, y, active=False):
    color = ORANGE if active else "#8291A3"
    rect = RoundedRectangle(
        width=4.75,
        height=0.41,
        corner_radius=0.04,
        stroke_color=color,
        stroke_width=2 if active else 1,
        fill_opacity=0,
    ).move_to([-0.25, y, 0])

    v = Text(vector, font="Consolas", font_size=14, color=color)
    v.move_to([-2.15, y, 0])

    off = Text(offset, font="Consolas", font_size=13, color=WHITE)
    off.move_to([-0.72, y, 0])

    label = Text(meaning, font="Arial", font_size=12, color=WHITE)
    label.move_to([0.88, y, 0])

    return VGroup(rect, v, off, label)


def show_row(scene, item, speed=0.20):
    rect, vector, offset, label = item
    scene.play(Create(rect), run_time=speed)
    scene.play(
        Write(vector),
        Write(offset),
        Write(label),
        run_time=speed,
    )


def add_table_header(scene, title_text):
    title = Text(title_text, font="Arial", font_size=20, weight=BOLD)
    title.move_to([-0.25, 2.28, 0])
    columns = VGroup(
        Text("ВЕКТОР", font="Arial", font_size=10, color=MUTED),
        Text("СМЕЩЕНИЕ", font="Arial", font_size=10, color=MUTED),
        Text("СОБЫТИЕ", font="Arial", font_size=10, color=MUTED),
    )
    columns[0].move_to([-2.15, 1.83, 0])
    columns[1].move_to([-0.72, 1.83, 0])
    columns[2].move_to([0.88, 1.83, 0])
    scene.play(Write(title), run_time=0.35)
    scene.play(*[Write(x) for x in columns], run_time=0.35)


def show_code_line(scene, heading_text, code_text, y_title=-2.65,
                   y_code=-3.25, font_size=14):
    heading = Text(
        heading_text, font="Arial", font_size=15,
        color=MUTED, weight=BOLD
    ).move_to([0, y_title, 0])
    code = Text(
        code_text, font="Consolas", font_size=font_size,
        color=WHITE
    ).move_to([0, y_code, 0])
    scene.play(Write(heading), run_time=0.3)
    scene.play(Write(code), run_time=0.8)
    return heading, code


class PageFaultScene(Scene):
    def construct(self):
        self.camera.background_color = BG

        title = Text(
            "PAGE FAULT - ИСКЛЮЧЕНИЕ ПРОЦЕССОРА",
            font="Arial", font_size=25, weight=BOLD
        ).move_to([0, 3.48, 0])
        subtitle = Text(
            "Vector 14 / 0x0E · исключение при обращении к памяти",
            font="Arial", font_size=14, color=MUTED
        ).move_to([0, 3.05, 0])
        self.play(Write(title), Write(subtitle), run_time=0.8)

        instruction = outline_panel(
            "ИНСТРУКЦИЯ ПРОГРАММЫ",
            ["mov rax, [rbx]", "RBX = 0x0000000040001000"],
            [-4.95, 1.02, 0], 3.25, 1.22,
            color=BLUE, title_size=14, body_size=10
        )
        mmu = outline_panel(
            "MMU / PAGE TABLES",
            ["проверка прав и отображения", "страница отсутствует (not present)"],
            [-4.95, -0.83, 0], 3.25, 1.30,
            color=RED, title_size=15, body_size=10
        )
        show_panel(self, instruction)
        show_panel(self, mmu)
        access_arrow = Arrow(
            instruction.get_bottom(), mmu.get_top(),
            color=RED, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(access_arrow), run_time=0.55)

        add_table_header(self, "СТАКАН АДРЕСОВ — IDT")

        # Соседние исключения вокруг Page Fault.
        rows_data = [
            ("0x0B", "+0x0B0", "#NP - сегмент отсутствует"),
            ("0x0C", "+0x0C0", "#SS - ошибка стека"),
            ("0x0D", "+0x0D0", "#GP - защита"),
            ("0x0E", "+0x0E0", "#PF - PAGE FAULT"),
            ("0x0F", "+0x0F0", "зарезервирован"),
            ("0x10", "+0x100", "#MF - x87 FPU"),
            ("0x11", "+0x110", "#AC - выравнивание"),
        ]
        rows = [
            idt_row(v, off, meaning, 1.42 - i * 0.47, active=(v == "0x0E"))
            for i, (v, off, meaning) in enumerate(rows_data)
        ]
        for item in rows:
            show_row(self, item)

        mmu_to_idt = Arrow(
            mmu.get_right(), rows[3].get_left(),
            color=ORANGE, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(mmu_to_idt), run_time=0.55)

        state = outline_panel(
            "СОСТОЯНИЕ CPU",
            ["CR2 = 0x0000000040001000", "Error code = 0x04"],
            [4.85, 1.05, 0], 3.25, 1.32,
            color=ORANGE, title_size=15, body_size=10
        )
        handler = outline_panel(
            "ОБРАБОТЧИК #PF",
            ["сохранение регистров", "чтение CR2 и кода ошибки", "CALL do_page_fault"],
            [4.85, -0.85, 0], 3.25, 1.48,
            color=GREEN, title_size=15, body_size=10
        )
        show_panel(self, state)
        to_state = Arrow(
            rows[3].get_right(), state.get_left(),
            color=GREEN, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(to_state), run_time=0.55)
        show_panel(self, handler)

        note = Text(
            "Код ошибки 0x04 здесь иллюстрирует чтение из user-mode отсутствующей страницы.",
            font="Arial", font_size=10, color=MUTED
        ).move_to([0, -2.08, 0])
        self.play(Write(note), run_time=0.45)

        heading = Text(
            "ПОСЛЕДОВАТЕЛЬНОСТЬ ОБРАБОТКИ ИСКЛЮЧЕНИЯ",
            font="Arial", font_size=14, color=MUTED, weight=BOLD
        ).move_to([0, -2.52, 0])
        line1 = Text(
            "CPU: frame + error code  ->  PUSH regs  ->  MOV from CR2",
            font="Consolas", font_size=12, color=WHITE
        ).move_to([0, -2.95, 0])
        line2 = Text(
            "JMP common_entry  ->  CALL do_page_fault  ->  RET  ->  IRETQ",
            font="Consolas", font_size=12, color=WHITE
        ).move_to([0, -3.30, 0])
        self.play(Write(heading), run_time=0.35)
        self.play(Write(line1), run_time=0.55)
        self.play(Write(line2), run_time=0.55)

        # Переход на заключительный экран без self.clear():
        # старые элементы уходят одновременно с появлением новых.
        self.wait(1.0)

        end_title = Text(
            "ЧЕМ МОЖЕТ ЗАКОНЧИТЬСЯ PAGE FAULT?",
            font="Arial", font_size=23, weight=BOLD
        ).move_to([0, 2.65, 0])
        recover = outline_panel(
            "ОШИБКУ МОЖНО ИСПРАВИТЬ",
            ["ОС загружает или отображает страницу", "IRETQ -> повтор проблемной MOV"],
            [-3.0, 0.45, 0], 5.4, 2.0,
            color=GREEN, title_size=15, body_size=12
        )
        fatal = outline_panel(
            "ДОСТУП НЕДОПУСТИМ",
            ["ОС формирует SIGSEGV", "процесс может завершиться"],
            [3.0, 0.45, 0], 5.4, 2.0,
            color=RED, title_size=15, body_size=12
        )

        # Не возникает пустого чёрного кадра между двумя частями сцены.
        old_objects = list(self.mobjects)
        self.play(
            *[FadeOut(mob) for mob in old_objects],
            Write(end_title),
            Create(recover[0]),
            Create(fatal[0]),
            run_time=0.65,
        )
        self.play(
            Write(recover[1]),
            Write(recover[2]),
            Write(fatal[1]),
            Write(fatal[2]),
            run_time=0.7,
        )

        footer = Text(
            "Page Fault не всегда означает аварийное завершение программы.",
            font="Arial", font_size=14, color=MUTED
        ).move_to([0, -2.0, 0])
        self.play(Write(footer), run_time=0.45)
        self.wait(2)
