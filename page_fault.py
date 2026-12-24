from manim import *
import re
from html import escape
import manimpango

# Единый однотонный фон и исходный стиль контурных панелей.
BG = "#000000"
WHITE = "#E5E7EB"
MUTED = "#AAB7C4"
BLUE = "#60A5FA"
ORANGE = "#F59E0B"
GREEN = "#4ADE80"
RED = "#F87171"
PURPLE = "#A78BFA"

# Сохраняем исходные шрифты. На системах без Arial/Consolas — близкие аналоги.
fonts = set(manimpango.list_fonts())
SANS = "Arial" if "Arial" in fonts else "Liberation Sans"
MONO = "Consolas" if "Consolas" in fonts else "DejaVu Sans Mono"
CYAN = "#67E8F9"

# Подсветка команд, регистров, чисел, меток и имён функций.
MNEMONICS = set("mov movabs push_gprs pop_gprs and cld call test jnz add iretq jmp ret push pop".split())
REGISTERS = set("rax rbx rcx rdx rsi rdi rbp rsp rip rflags eax cr2 cs ss idtr df if".split())
REGISTERS.update("r" + str(i) for i in range(8, 16))
SYNTAX = re.compile(r"0[xX][0-9a-fA-F]+|[0-9A-Fa-f]{8,16}(?![\w])|[A-Za-z_][A-Za-z_0-9]*|\d+|.", re.S)


def syntax_text(line, size):
    parts = []
    for token in SYNTAX.findall(line):
        lower = token.lower()
        if lower in MNEMONICS:
            color = BLUE
        elif lower in REGISTERS:
            color = CYAN
        elif lower.startswith("0x") or token.isdigit() or re.fullmatch(r"[0-9A-Fa-f]{8,16}", token):
            color = ORANGE
        elif lower in {"pf_entry", "pf_dispatch", "fatal", "terminate_current"}:
            color = PURPLE
        else:
            color = WHITE
        parts.append(f'<span foreground="{color}">{escape(token)}</span>')
    return MarkupText("".join(parts), font=MONO, font_size=size,
                      disable_ligatures=True)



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
        font=SANS,
        font_size=title_size,
        color=WHITE,
        weight=BOLD,
    ).move_to(box.get_top() + DOWN * 0.27)

    body = VGroup(*[
        syntax_text(line, body_size)
        for line in lines
    ]).arrange(DOWN, aligned_edge=ORIGIN, buff=0.08)

    if heading.width > width - 0.22:
        heading.scale_to_fit_width(width - 0.22)
    if code:
        body.arrange(DOWN, aligned_edge=LEFT, buff=0.075)
    if len(body) and body.width > width - 0.28:
        body.scale_to_fit_width(width - 0.28)
    if len(body) and body.height > height - 0.63:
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

    v = Text(vector, font=MONO, font_size=14, color=color)
    v.move_to([-2.15, y, 0])

    off = Text(offset, font=MONO, font_size=13, color=WHITE)
    off.move_to([-0.72, y, 0])

    label = Text(meaning, font=SANS, font_size=12, color=WHITE)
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
    title = Text(title_text, font=SANS, font_size=20, weight=BOLD)
    if title.width > 4.75:
        title.scale_to_fit_width(4.75)
    title.move_to([-0.25, 2.28, 0])
    columns = VGroup(
        Text("ВЕКТОР", font=SANS, font_size=10, color=MUTED),
        Text("ОТ IDTR.base", font=SANS, font_size=10, color=MUTED),
        Text("СОБЫТИЕ", font=SANS, font_size=10, color=MUTED),
    )
    columns[0].move_to([-2.15, 1.83, 0])
    columns[1].move_to([-0.72, 1.83, 0])
    columns[2].move_to([0.88, 1.83, 0])
    scene.play(Write(title), run_time=0.35)
    scene.play(*[Write(x) for x in columns], run_time=0.35)


def show_code_line(scene, heading_text, code_text, y_title=-2.65,
                   y_code=-3.25, font_size=14):
    heading = Text(
        heading_text, font=SANS, font_size=15,
        color=MUTED, weight=BOLD
    ).move_to([0, y_title, 0])
    code = syntax_text(code_text, font_size).move_to([0, y_code, 0])
    scene.play(Write(heading), run_time=0.3)
    scene.play(Write(code), run_time=0.8)
    return heading, code


def cpu_mmu():
    """Вместо прямоугольника MMU: процессор и фрагмент таблицы страниц."""
    chip = Rectangle(width=2.40, height=1.00, stroke_color=RED,
                     stroke_width=3, fill_color=BG, fill_opacity=1
                     ).move_to([-5.22, -0.46, 0])
    pins = VGroup()
    for x in np.linspace(-6.19, -4.25, 7):
        for y in (0.105, -1.025):
            pins.add(Rectangle(width=0.105, height=0.13, stroke_width=0,
                               fill_color=RED, fill_opacity=1).move_to([x, y, 0]))
    for y in np.linspace(-0.80, -0.12, 4):
        for x in (-6.485, -3.955):
            pins.add(Rectangle(width=0.13, height=0.095, stroke_width=0,
                               fill_color=RED, fill_opacity=1).move_to([x, y, 0]))
    chip_label = Text("CPU: MMU", font=SANS, font_size=16, color=RED,
                      weight=BOLD).move_to([-5.28, -0.27, 0])
    chip_group = VGroup(pins, chip, chip_label)

    table = RoundedRectangle(width=2.96, height=1.30, corner_radius=0.06,
                             stroke_color=RED, stroke_width=2.4,
                             fill_color=BG, fill_opacity=1
                             ).move_to([-4.78, -1.34, 0])
    table_title = Text("Page tables", font=SANS, font_size=14,
                       color=WHITE, weight=BOLD).move_to([-4.78, -0.87, 0])
    headers = VGroup(
        Text("Виртуальная", font=SANS, font_size=10, color=CYAN),
        Text("Физическая", font=SANS, font_size=10, color=CYAN),
    )
    headers[0].move_to([-5.49, -1.09, 0])
    headers[1].move_to([-4.04, -1.09, 0])
    grid = VGroup(
        Line([-6.22, -1.20, 0], [-3.34, -1.20, 0], color=MUTED, stroke_width=0.8),
        Line([-4.78, -1.20, 0], [-4.78, -1.68, 0], color=MUTED, stroke_width=0.8),
        Line([-6.22, -1.68, 0], [-3.34, -1.68, 0], color=MUTED, stroke_width=0.8),
    )
    virtual = syntax_text("0x40001000", 12).move_to([-5.50, -1.42, 0])
    physical = VGroup(
        Text("страница", font=SANS, font_size=11, color=RED),
        Text("отсутствует", font=SANS, font_size=11, color=RED),
    ).arrange(DOWN, buff=0.035).move_to([-4.04, -1.43, 0])
    details = syntax_text("P=0    смещение: +0x38", 10).move_to([-4.78, -1.84, 0])
    table_group = VGroup(table, table_title, headers, grid, virtual, physical, details)
    return VGroup(chip_group, table_group).shift(DOWN * 0.10)


def show_mmu(scene, mmu):
    chip, table = mmu
    scene.play(Create(chip[0]), Create(chip[1]), Write(chip[2]), run_time=0.40)
    scene.play(FadeIn(table[0]), Write(table[1]), run_time=0.30)
    scene.play(Write(table[2]), Create(table[3]), Write(table[4]),
               run_time=0.60)
    scene.play(Write(table[5]), Write(table[6]), run_time=0.45)


def show_code_step(scene, code_panel, lines, context_panel, heading, explanation,
                   color=ORANGE, result=None, seconds=4):
    """Сохраняем синхронное выделение кода и пояснения, по одному шагу за раз."""
    code = VGroup(*[code_panel[2][i] for i in lines])
    code_mark = SurroundingRectangle(code, color=color, buff=0.07, stroke_width=2)

    step_title = Text(heading, font=SANS, font_size=20, color=color, weight=BOLD)
    body = VGroup(*[syntax_text(line, 16) for line in explanation]
                  ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    pieces = [step_title, body]
    if result:
        pieces.append(syntax_text(result, 15))
    info = VGroup(*pieces).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
    if info.width > context_panel[0].width - 0.60:
        info.scale_to_fit_width(context_panel[0].width - 0.60)
    if info.height > context_panel[0].height - 1.15:
        info.scale_to_fit_height(context_panel[0].height - 1.15)
    info.move_to(context_panel[0].get_center() + DOWN * 0.15)
    info.align_to(context_panel[0], LEFT).shift(RIGHT * 0.30)
    info_mark = SurroundingRectangle(info, color=color, buff=0.12, stroke_width=2)
    scene.play(Create(code_mark), Write(info), Create(info_mark), run_time=0.65)
    scene.wait(seconds)
    scene.play(Uncreate(code_mark), FadeOut(info), Uncreate(info_mark), run_time=0.30)


class PageFaultScene(Scene):
    def construct(self):
        self.camera.background_color = BG

        title = Text(
            "PAGE FAULT - ИСКЛЮЧЕНИЕ ПРОЦЕССОРА",
            font=SANS, font_size=25, weight=BOLD
        ).move_to([0, 3.48, 0])
        subtitle = Text(
            "Vector 14 / 0x0E · исключение при обращении к памяти",
            font=SANS, font_size=14, color=MUTED
        ).move_to([0, 3.05, 0])
        self.play(Write(title), Write(subtitle), run_time=0.8)

        instruction = outline_panel(
            "ИНСТРУКЦИИ ПРОГРАММЫ",
            ["00401000  movabs rbx, 0x40001038", "0040100A  mov rax, [rbx]", "RBX = 0x40001038"],
            [-4.95, 1.02, 0], 3.25, 1.45,
            color=BLUE, title_size=14, body_size=10, code=True
        )
        mmu = cpu_mmu()
        self.play(Create(instruction[0]), Write(instruction[1]), run_time=0.45)
        self.play(Write(instruction[2][0]), run_time=0.5)
        self.play(Indicate(instruction[2][0], color=BLUE))
        self.wait(0.7)
        self.play(Write(instruction[2][1]), Write(instruction[2][2]), run_time=0.5)
        self.play(Indicate(instruction[2][1], color=ORANGE))
        show_mmu(self, mmu)
        access_arrow = Arrow(
            instruction.get_bottom(), [-4.95, -0.035, 0],
            color=RED, buff=0.035, stroke_width=3, max_tip_length_to_length_ratio=0.45
        )
        self.play(GrowArrow(access_arrow), run_time=0.55)

        state = outline_panel(
            "СОСТОЯНИЕ CPU",
            ["CR2 = 0x0000000040001038",
             "Адрес обращения к данным",
             "В стек: RIP = 0x0040100A",
             "Адрес команды для повтора",
             "В стек: error code = 0x04",
             "P=0: нет; W=0: чтение; U=1: user"],
            [4.85, 1.12, 0], 3.25, 2.02,
            color=ORANGE, title_size=15, body_size=12, code=True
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
            [-3.34, -0.96, 0], rows[3].get_left(),
            color=ORANGE, buff=0.04, stroke_width=3
        )
        irq_label = Text("прерывание", font=SANS, font_size=10,
                         color=ORANGE).move_to([-3.09, -0.04, 0])
        if irq_label.width > 0.86:
            irq_label.scale_to_fit_width(0.86)
        self.play(GrowArrow(mmu_to_idt), Write(irq_label), run_time=0.55)

        handler = outline_panel(
            "ОБРАБОТЧИК #PF",
            ["запись: IDTR.base + 0xE0",
             "offset (части 32:16:16 бит):",
             "FFFFFFFF:8100:2000",
             "RIP = 0xFFFFFFFF81002000"],
            [4.85, -0.85, 0], 3.25, 1.64,
            color=GREEN, title_size=15, body_size=10, code=True
        )
        show_panel(self, handler)
        to_handler = Arrow(
            rows[3].get_right(), handler.get_left(),
            color=GREEN, buff=0.08, stroke_width=3
        )
        self.play(GrowArrow(to_handler), run_time=0.55)

        note = Text(
            "IDTR.base = 0xFFFFFFFF82000000 (условно) · дескриптор IDT = 16 байт",
            font=SANS, font_size=13, color=MUTED
        ).move_to([0, -2.08, 0])
        self.play(Write(note), run_time=0.45)
        show_code_line(
            self, "АДРЕС ДЕСКРИПТОРА #PF В IDT",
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
            "ЧТО ПРОИСХОДИТ ПРИ ВЫПОЛНЕНИИ", [],
            [3.45, -0.05, 0], 5.8, 5.0,
            color=ORANGE, title_size=15, body_size=15
        )
        # Рамка и заголовок обработчика остаются на экране и превращаются
        # в рамку листинга. Остальные части исходной схемы исчезают.
        keep = {id(title), id(subtitle), id(handler[0]), id(handler[1])}
        old_objects = [mob for mob in self.mobjects if id(mob) not in keep]
        self.play(*[FadeOut(mob) for mob in old_objects], run_time=0.50)
        self.play(Transform(handler[0], listing[0]),
                  FadeOut(handler[1]), run_time=1.05)
        self.play(Write(listing[1]), Write(listing[2]), run_time=1.0)
        show_panel(self, context)
        link = Arrow(listing.get_right(), context.get_left(), color=GREEN, buff=0.08)
        self.play(GrowArrow(link), run_time=0.45)
        model = Text(
            "Учебный пример x86-64. Адреса условные, функции ОС упрощены.",
            font=SANS, font_size=12, color=MUTED
        ).move_to([0, -3.22, 0])
        self.play(Write(model), run_time=0.4)
        show_code_step(
            self, listing, [1], context, "1. Сохранение регистров",
            ["Процессор уже перешёл на стек ядра.",
             "В стеке лежат адрес возврата и код ошибки.",
             "PUSH_GPRS сохраняет 15 регистров."],
            result="15 × 8 = 120 байт", seconds=5
        )
        show_code_step(
            self, listing, [2, 3], context, "2. Передача причины ошибки",
            ["Из CR2 берём адрес данных.",
             "Из стека берём код ошибки.",
             "Он смещён на 120 байт (0x78)."],
            result="RDI = 0x40001038; RSI = 0x04", seconds=5
        )
        show_code_step(
            self, listing, [4, 5, 6, 7, 8], context, "3. Проверка доступа в ОС",
            ["R12 запоминает положение стека.",
             "RSP выравнивается, CLD сбрасывает DF.",
             "pf_dispatch проверяет адрес и права.",
             "Затем исходное положение стека возвращается."],
            result="Результат проверки ОС — в EAX", seconds=6
        )
        show_code_step(
            self, listing, [9, 10], context, "4. Выбор дальнейшего действия",
            ["TEST проверяет, равен ли EAX нулю.",
             "EAX = 0: ошибка исправлена.",
             "EAX ≠ 0: JNZ переходит к fatal."],
            seconds=5
        )
        show_code_step(
            self, listing, [11, 12, 13], context, "5. Если доступ разрешён",
            ["POP_GPRS возвращает значения регистров.",
             "ADD убирает код ошибки со стека.",
             "IRETQ возвращает управление программе.",
             "Команда MOV выполняется повторно."],
            color=GREEN, result="RIP = 0x0040100A", seconds=6
        )
        show_code_step(
            self, listing, [14], context, "6. Если доступ запрещён",
            ["JNZ передаёт управление метке fatal.",
             "Команды восстановления пропускаются.",
             "В этом примере ОС завершает процесс."],
            color=RED, result="Повторного выполнения MOV нет", seconds=5
        )

        # Заключительная схема по-прежнему состоит из двух исходных
        # панелей, теперь обе ветви исходят из результата pf_dispatch.
        end_title = Text(
            "ЧЕМ МОЖЕТ ЗАКОНЧИТЬСЯ PAGE FAULT?",
            font=SANS, font_size=23, weight=BOLD
        ).move_to([0, 2.65, 0])
        recover = outline_panel(
            "ОШИБКУ МОЖНО ИСПРАВИТЬ",
            ["EAX = 0: JNZ не выполнен", "Страница отображена ОС", "IRETQ: RIP = 0x0040100A", "повтор MOV RAX, [RBX]"],
            [-3.0, 0.0, 0], 5.4, 2.0,
            color=GREEN, title_size=15, body_size=12, code=True
        )
        fatal = outline_panel(
            "ДОСТУП НЕДОПУСТИМ",
            ["EAX ≠ 0: JNZ → fatal", "ОС формирует SIGSEGV (Linux)", "по умолчанию процесс завершается"],
            [3.0, 0.0, 0], 5.4, 2.0,
            color=RED, title_size=15, body_size=12, code=True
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
            "При исправлении ошибки программа продолжает выполнение.",
            font=SANS, font_size=14, color=MUTED
        ).move_to([0, -2.0, 0])
        self.play(Write(footer), run_time=0.45)
        self.wait(2)
