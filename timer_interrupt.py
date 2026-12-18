from manim import *

# Единый однотонный фон и исходный стиль контурных панелей.
BG = "#000000"
WHITE = "#E5E7EB"
MUTED = "#AAB7C4"
BLUE = "#60A5FA"
ORANGE = "#F59E0B"
GREEN = "#4ADE80"
RED = "#F87171"
PURPLE = "#A78BFA"


def outline_panel(title, lines, center, width, height, color=BLUE,
                  title_size=16, body_size=12, code=False):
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

    if heading.width > width - 0.22:
        heading.scale_to_fit_width(width - 0.22)
    if code:
        body.arrange(DOWN, aligned_edge=LEFT, buff=0.075)
    if body.width > width - 0.28:
        body.scale_to_fit_width(width - 0.28)
    if body.height > height - 0.63:
        body.scale_to_fit_height(height - 0.63)
    body.move_to(box.get_center() + DOWN * 0.17)
    if code:
        body.align_to(box, LEFT).shift(RIGHT * 0.18)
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
    if label.width > 2.20:
        label.scale_to_fit_width(2.20)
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
    if title.width > 4.75:
        title.scale_to_fit_width(4.75)
    title.move_to([-0.25, 2.28, 0])
    columns = VGroup(
        Text("ВЕКТОР", font="Arial", font_size=10, color=MUTED),
        Text("ОТ IDTR.base", font="Arial", font_size=10, color=MUTED),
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


def show_code_step(scene, code_panel, lines, context_panel, explanation, color=ORANGE):
    """Синхронно выделить строки листинга и соответствующие изменения."""
    code = VGroup(*[code_panel[2][i] for i in lines])
    info = VGroup(*[context_panel[2][i] for i in explanation])
    code_mark = SurroundingRectangle(code, color=color, buff=0.07, stroke_width=2)
    info_mark = SurroundingRectangle(info, color=color, buff=0.07, stroke_width=2)
    scene.play(Create(code_mark), Create(info_mark), run_time=0.35)
    scene.wait(2.0)
    scene.play(Uncreate(code_mark), Uncreate(info_mark), run_time=0.25)


class TimerInterruptScene(Scene):
    def construct(self):
        self.camera.background_color = BG

        title = Text(
            "АППАРАТНОЕ ПРЕРЫВАНИЕ ОТ ТАЙМЕРА",
            font="Arial", font_size=25, weight=BOLD
        ).move_to([0, 3.48, 0])
        subtitle = Text(
            "x86-64 · Local APIC Timer · vector 0xEC (пример)",
            font="Arial", font_size=14, color=MUTED
        ).move_to([0, 3.05, 0])
        self.play(Write(title), Write(subtitle), run_time=0.8)

        cpu = outline_panel(
            "CPU",
            ["mov eax, 1  ; выполнена", "add eax, 2  ; следующая", "RIP = 0x00401005; IF=1"],
            [-4.95, 1.02, 0], 3.25, 1.48,
            color=BLUE, title_size=17, body_size=12
        )
        timer = outline_panel(
            "LOCAL APIC TIMER",
            ["счётчик дошёл до нуля", "CPU получает vector 0xEC"],
            [-4.95, -0.83, 0], 3.25, 1.30,
            color=ORANGE, title_size=15, body_size=11
        )
        show_panel(self, cpu)
        self.play(Indicate(cpu[2][0], color=BLUE))
        show_panel(self, timer)

        source_arrow = Arrow(
            timer.get_top(), cpu.get_bottom(),
            color=ORANGE, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(source_arrow), run_time=0.55)

        add_table_header(self, "ТАБЛИЦА ДЕСКРИПТОРОВ ПРЕРЫВАНИЙ (IDT)")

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
            ["IDTR.base + 0xEC × 16", "= IDTR.base + 0xEC0", "= 0xFFFFFFFF82000EC0"],
            [4.85, 1.05, 0], 3.25, 1.32,
            color=GREEN, title_size=15, body_size=11
        )
        handler = outline_panel(
            "ТОЧКА ВХОДА",
            ["offset (части 32:16:16 бит):", "FFFFFFFF:8100:3000", "RIP = 0xFFFFFFFF81003000", "timer_entry → код обработчика"],
            [4.85, -0.85, 0], 3.25, 1.64,
            color=BLUE, title_size=15, body_size=10
        )
        show_panel(self, address)
        to_address = Arrow(
            rows[3].get_right(), address.get_left(),
            color=GREEN, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(to_address), run_time=0.55)
        show_panel(self, handler)
        to_handler = Arrow(address.get_bottom(), handler.get_top(), color=GREEN,
                           buff=0.08, stroke_width=3)
        self.play(GrowArrow(to_handler), run_time=0.55)

        neighbour_note = Text(
            "IDTR.base = 0xFFFFFFFF82000000 (условно) · 16 байт на запись · 0xEC = 236",
            font="Arial", font_size=13, color=MUTED
        ).move_to([0, -2.08, 0])
        self.play(Write(neighbour_note), run_time=0.45)
        show_code_line(
            self, "АДРЕС ЗАПИСИ IDT, НЕ АДРЕС КОДА",
            "0xFFFFFFFF82000000 + 236 × 16 = 0xFFFFFFFF82000EC0",
            y_title=-2.65, y_code=-3.15, font_size=14
        )
        self.play(Indicate(handler[2][2], color=GREEN))
        self.wait(2)

        # Код именно по адресу, полученному из дескриптора IDT.
        # PUSH_GPRS: push rax, rbx, rcx, rdx, rsi, rdi, rbp,
        # затем push r8 .. r15 (каждый PUSH — отдельная инструкция).
        # POP_GPRS: строго обратный порядок; R12 сохраняется вызываемой
        # функцией (System V AMD64). Пропущены детали входа реального ядра.
        # При CPL3->CPL0, IST=0 CPU выбирает стек TSS.RSP0,
        # interrupt gate сбрасывает IF; IRETQ восстанавливает контекст.
        listing = outline_panel(
            "КОД ПО АДРЕСУ 0xFFFFFFFF81003000",
            ["timer_entry:", "PUSH_GPRS", "mov r12, rsp",
             "and rsp, -16", "cld", "call timer_tick",
             "mov rsp, r12", "POP_GPRS", "iretq"],
            [-3.45, -0.05, 0], 5.8, 5.0,
            color=BLUE, title_size=15, body_size=17, code=True
        )
        context = outline_panel(
            "ЧТО ПРОИСХОДИТ ПРИ ВЫПОЛНЕНИИ",
            ["CPL3 → CPL0; стек TSS.RSP0; IF=0.",
             "CPU: SS, RSP, RFLAGS, CS, RIP; без error code.",
             "PUSH_GPRS: сохранены 15 регистров.",
             "R12 хранит RSP; выравнивание, DF=0.",
             "timer_tick: учёт времени, таймеры, EOI.",
             "RET → продолжение обработчика.",
             "POP_GPRS восстанавливает EAX=1.",
             "IRETQ: восстановлены RIP и RFLAGS."],
            [3.45, -0.05, 0], 5.8, 5.0,
            color=ORANGE, title_size=15, body_size=15
        )
        old_objects = [mob for mob in self.mobjects if mob is not title and mob is not subtitle]
        self.play(*[FadeOut(mob) for mob in old_objects],
                  Create(listing[0]), run_time=0.65)
        self.play(Write(listing[1]), Write(listing[2]), run_time=0.9)
        show_panel(self, context)
        link = Arrow(listing.get_right(), context.get_left(), color=BLUE, buff=0.08)
        self.play(GrowArrow(link), run_time=0.45)
        model = Text(
            "Учебный листинг x86-64: прерывание из user mode, условные адреса и функции ОС.",
            font="Arial", font_size=12, color=MUTED
        ).move_to([0, -3.22, 0])
        self.play(Write(model), run_time=0.4)
        show_code_step(self, listing, [1], context, [0, 1, 2])
        show_code_step(self, listing, [2, 3, 4, 5, 6], context, [3, 4, 5])
        show_code_step(self, listing, [7, 8], context, [6, 7], color=GREEN)

        # Связываем IRETQ с той самой программой с первого кадра.
        resumed = outline_panel(
            "ПРОДОЛЖЕНИЕ ПРОГРАММЫ",
            ["00401000   mov eax, 1   (уже выполнена)",
             "00401005   add eax, 2   (EAX = 3)",
             "RIP → 0x00401008"],
            [0, -0.2, 0], 8.0, 2.4, color=GREEN,
            title_size=20, body_size=16, code=True
        )
        conclusion = Text(
            "IRETQ → сохранённый RIP 0x00401005; MOV не повторяется (без смены задачи).",
            font="Arial", font_size=14, color=MUTED
        ).move_to([0, -2.2, 0])
        self.play(Indicate(listing[2][-1], color=GREEN))
        old_objects = [mob for mob in self.mobjects if mob is not title and mob is not subtitle]
        self.play(*[FadeOut(mob) for mob in old_objects],
                  Create(resumed[0]), run_time=0.65)
        self.play(Write(resumed[1]), Write(resumed[2]), Write(conclusion), run_time=0.8)
        self.play(Indicate(resumed[2][1], color=GREEN))
        self.wait(3)
