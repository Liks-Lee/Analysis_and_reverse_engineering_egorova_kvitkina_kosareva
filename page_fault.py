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
            "ИНСТРУКЦИИ ПРОГРАММЫ",
            ["00401000  movabs rbx, 0x40001038", "0040100A  mov rax, [rbx]", "RBX = 0x40001038"],
            [-4.95, 1.02, 0], 3.25, 1.45,
            color=BLUE, title_size=14, body_size=10
        )
        mmu = outline_panel(
            "MMU / PAGE TABLES",
            ["страница: 0x40001000", "адрес внутри: +0x38", "P=0: страница отсутствует"],
            [-4.95, -0.83, 0], 3.25, 1.30,
            color=RED, title_size=15, body_size=10
        )
        self.play(Create(instruction[0]), Write(instruction[1]), run_time=0.45)
        self.play(Write(instruction[2][0]), run_time=0.5)
        self.play(Indicate(instruction[2][0], color=BLUE))
        self.wait(0.7)
        self.play(Write(instruction[2][1]), Write(instruction[2][2]), run_time=0.5)
        self.play(Indicate(instruction[2][1], color=ORANGE))
        show_panel(self, mmu)
        access_arrow = Arrow(
            instruction.get_bottom(), mmu.get_top(),
            color=RED, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(access_arrow), run_time=0.55)

        state = outline_panel(
            "СОСТОЯНИЕ CPU",
            ["CR2 = 0x0000000040001038",
             "адрес обращения, не RIP",
             "error code = 0x04",
             "P=0: нет; W=0: чтение; U=1: user",
             "сохранён RIP = 0x0040100A"],
            [4.85, 1.04, 0], 3.25, 1.86,
            color=ORANGE, title_size=15, body_size=10
        )
        show_panel(self, state)
        self.wait(0.8)

        add_table_header(self, "ТАБЛИЦА ДЕСКРИПТОРОВ ПРЕРЫВАНИЙ (IDT)")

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

        handler = outline_panel(
            "ОБРАБОТЧИК #PF",
            ["запись: IDTR.base + 0xE0",
             "offset (части 32:16:16 бит):",
             "FFFFFFFF:8100:2000",
             "RIP = 0xFFFFFFFF81002000"],
            [4.85, -0.85, 0], 3.25, 1.64,
            color=GREEN, title_size=15, body_size=10
        )
        show_panel(self, handler)
        to_handler = Arrow(
            rows[3].get_right(), handler.get_left(),
            color=GREEN, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(to_handler), run_time=0.55)

        note = Text(
            "IDTR.base = 0xFFFFFFFF82000000 (условно) · дескриптор IDT = 16 байт",
            font="Arial", font_size=13, color=MUTED
        ).move_to([0, -2.08, 0])
        self.play(Write(note), run_time=0.45)
        show_code_line(
            self, "АДРЕС ЗАПИСИ IDT, НЕ АДРЕС КОДА",
            "0xFFFFFFFF82000000 + 0x0E × 16 = 0xFFFFFFFF820000E0",
            y_title=-2.65, y_code=-3.15, font_size=14
        )
        self.play(Indicate(handler[2][3], color=GREEN))
        self.wait(2)

        # Тот же адрес из дескриптора ведёт к листингу. Сохраняем фон,
        # исходный стиль панелей и цвет обработчика, не меняем главную схему.
        # PUSH_GPRS: push rax, rbx, rcx, rdx, rsi, rdi, rbp,
        # затем push r8 .. r15 (каждый PUSH — отдельная инструкция).
        # POP_GPRS: строго обратный порядок; R12 сохраняется вызываемой
        # функцией (System V AMD64). Пропущены детали входа реального ядра.
        # При CPL3->CPL0, IST=0 CPU выбирает стек TSS.RSP0,
        # interrupt gate сбрасывает IF; IRETQ восстанавливает контекст.
        listing = outline_panel(
            "КОД ПО АДРЕСУ 0xFFFFFFFF81002000",
            ["pf_entry:", "PUSH_GPRS", "mov rdi, cr2",
             "mov rsi, [rsp + 0x78]", "mov r12, rsp", "and rsp, -16",
             "cld", "call pf_dispatch", "mov rsp, r12", "test eax, eax",
             "jnz fatal", "POP_GPRS", "add rsp, 8", "iretq",
             "fatal: jmp terminate_current"],
            [-3.45, -0.05, 0], 5.8, 5.0,
            color=GREEN, title_size=15, body_size=15, code=True
        )
        context = outline_panel(
            "ЧТО ПРОИСХОДИТ ПРИ ВЫПОЛНЕНИИ",
            ["CPL3 → CPL0; стек TSS.RSP0; IF=0.",
             "CPU: SS, RSP, RFLAGS, CS, RIP + error code 0x04.",
             "PUSH_GPRS: 15 регистров = 120 байт.",
             "CR2 → RDI; код ошибки → RSI.",
             "R12 хранит RSP; выравнивание, DF=0.",
             "pf_dispatch проверяет область и права.",
             "RET → обработчик; EAX=0 / EAX≠0.",
             "EAX=0: POP, убрать error code, IRETQ.",
             "EAX≠0: переход fatal (SIGSEGV)."],
            [3.45, -0.05, 0], 5.8, 5.0,
            color=ORANGE, title_size=15, body_size=15
        )
        old_objects = [mob for mob in self.mobjects if mob is not title and mob is not subtitle]
        self.play(*[FadeOut(mob) for mob in old_objects],
                  Create(listing[0]), run_time=0.65)
        self.play(Write(listing[1]), Write(listing[2]), run_time=1.0)
        show_panel(self, context)
        link = Arrow(listing.get_right(), context.get_left(), color=GREEN, buff=0.08)
        self.play(GrowArrow(link), run_time=0.45)
        model = Text(
            "Учебный листинг x86-64: условные адреса и функции ОС, не код реального ядра.",
            font="Arial", font_size=12, color=MUTED
        ).move_to([0, -3.22, 0])
        self.play(Write(model), run_time=0.4)
        show_code_step(self, listing, [1], context, [0, 1, 2])
        show_code_step(self, listing, [2, 3], context, [3])
        show_code_step(self, listing, [4, 5, 6, 7, 8], context, [4, 5, 6])
        show_code_step(self, listing, [9, 10], context, [7, 8])
        show_code_step(self, listing, [11, 12, 13], context, [7], color=GREEN)
        show_code_step(self, listing, [14], context, [8], color=RED)

        # Заключительная схема по-прежнему состоит из двух исходных
        # панелей, теперь обе ветви исходят из результата pf_dispatch.
        end_title = Text(
            "ЧЕМ МОЖЕТ ЗАКОНЧИТЬСЯ PAGE FAULT?",
            font="Arial", font_size=23, weight=BOLD
        ).move_to([0, 2.65, 0])
        recover = outline_panel(
            "ОШИБКУ МОЖНО ИСПРАВИТЬ",
            ["EAX = 0: JNZ не выполнен", "Страница отображена ОС", "IRETQ: RIP = 0x0040100A", "повтор MOV RAX, [RBX]"],
            [-3.0, 0.0, 0], 5.4, 2.0,
            color=GREEN, title_size=15, body_size=12
        )
        fatal = outline_panel(
            "ДОСТУП НЕДОПУСТИМ",
            ["EAX ≠ 0: JNZ → fatal", "ОС формирует SIGSEGV (Linux)", "по умолчанию процесс завершается"],
            [3.0, 0.0, 0], 5.4, 2.0,
            color=RED, title_size=15, body_size=12
        )

        result = outline_panel(
            "РЕЗУЛЬТАТ PF_DISPATCH", ["TEST EAX, EAX → JNZ fatal"],
            [0, 1.65, 0], 5.7, 0.95, color=ORANGE,
            title_size=14, body_size=12
        )
        # Не возникает пустого чёрного кадра между двумя частями сцены.
        old_objects = list(self.mobjects)
        self.play(
            *[FadeOut(mob) for mob in old_objects],
            Write(end_title),
            Create(result[0]), Write(result[1]), Write(result[2]),
            run_time=0.65,
        )
        ok_arrow = Arrow(result.get_bottom(), recover.get_top(), color=GREEN, buff=0.06)
        fail_arrow = Arrow(result.get_bottom(), fatal.get_top(), color=RED, buff=0.06)
        self.play(GrowArrow(ok_arrow), GrowArrow(fail_arrow), run_time=0.55)
        self.play(Create(recover[0]), Create(fatal[0]), run_time=0.4)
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
