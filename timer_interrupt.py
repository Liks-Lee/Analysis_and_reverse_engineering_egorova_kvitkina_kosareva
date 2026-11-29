from manim import *

# Единый однотонный фон. Никаких фоновых прямоугольников и FadeIn/FadeOut.
BG = "#0F1720"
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


class TimerInterruptScene(Scene):
    def construct(self):
        self.camera.background_color = BG

        title = Text(
            "АППАРАТНОЕ ПРЕРЫВАНИЕ ОТ ТАЙМЕРА",
            font="Arial", font_size=25, weight=BOLD
        ).move_to([0, 3.48, 0])
        subtitle = Text(
            "Linux x86-64 · Local APIC Timer · vector 0xEC",
            font="Arial", font_size=14, color=MUTED
        ).move_to([0, 3.05, 0])
        self.play(Write(title), Write(subtitle), run_time=0.8)

        cpu = outline_panel(
            "CPU",
            ["IDTR", "RIP / CS / RFLAGS"],
            [-4.95, 1.02, 0], 3.25, 1.22,
            color=BLUE, title_size=17, body_size=12
        )
        timer = outline_panel(
            "LOCAL APIC TIMER",
            ["счётчик дошёл до нуля", "CPU получает vector 0xEC"],
            [-4.95, -0.83, 0], 3.25, 1.30,
            color=ORANGE, title_size=15, body_size=11
        )
        show_panel(self, cpu)
        show_panel(self, timer)

        source_arrow = Arrow(
            timer.get_top(), cpu.get_bottom(),
            color=ORANGE, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(source_arrow), run_time=0.55)

        add_table_header(self, "СТАКАН АДРЕСОВ — IDT")

        # Соседние векторы показаны кратко. 0xED/0xEE зависят от Hyper-V.
        rows_data = [
            ("0xE9", "+0xE90", "соседний вектор"),
            ("0xEA", "+0xEA0", "соседний вектор"),
            ("0xEB", "+0xEB0", "Posted MSI"),
            ("0xEC", "+0xEC0", "LOCAL APIC TIMER"),
            ("0xED", "+0xED0", "Hyper-V STIMER0*"),
            ("0xEE", "+0xEE0", "Hyper-V reenlight.*"),
            ("0xEF", "+0xEF0", "Managed IRQ shutdown"),
        ]
        rows = [
            idt_row(v, off, meaning, 1.42 - i * 0.47, active=(v == "0xEC"))
            for i, (v, off, meaning) in enumerate(rows_data)
        ]
        for item in rows:
            show_row(self, item)

        cpu_to_idt = Arrow(
            cpu.get_right(), rows[3].get_left(),
            color=ORANGE, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(cpu_to_idt), run_time=0.55)

        address = outline_panel(
            "АДРЕС ЗАПИСИ IDT",
            ["IDTR.base + 0xEC × 16", "= IDTR.base + 0xEC0"],
            [4.85, 1.05, 0], 3.25, 1.32,
            color=GREEN, title_size=15, body_size=11
        )
        handler = outline_panel(
            "ТОЧКА ВХОДА",
            ["asm_sysvec_apic_timer", "общая подготовка контекста", "CALL timer handler"],
            [4.85, -0.85, 0], 3.25, 1.48,
            color=BLUE, title_size=15, body_size=10
        )
        show_panel(self, address)
        to_address = Arrow(
            rows[3].get_right(), address.get_left(),
            color=GREEN, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(to_address), run_time=0.55)
        show_panel(self, handler)

        neighbour_note = Text(
            "* 0xED/0xEE — векторы Hyper-V при соответствующей конфигурации; "
            "0xEB — уведомление Posted MSI.",
            font="Arial", font_size=10, color=MUTED
        ).move_to([0, -2.08, 0])
        self.play(Write(neighbour_note), run_time=0.45)

        show_code_line(
            self,
            "ПОСЛЕДОВАТЕЛЬНОСТЬ ОБРАБОТКИ ПРЕРЫВАНИЯ",
            "PUSH regs  →  MOV args  →  JMP common_entry  →  CALL handler  →  RET  →  IRETQ",
            y_title=-2.72, y_code=-3.35, font_size=12
        )
        self.wait(2)
