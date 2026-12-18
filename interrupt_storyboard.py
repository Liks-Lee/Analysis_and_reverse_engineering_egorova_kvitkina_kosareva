"""Общий учебный сценарий. Адреса условные, только для визуализации x86-64.

Не является кодом настоящего ядра. Блоки PUSH_GPRS/POP_GPRS — макросы,
pf_dispatch/timer_tick — абстрактные функции ОС (см. README).
"""
from dataclasses import dataclass
from typing import Tuple

BASE = 0xFFFFFFFF82000000
PF_VECTOR = 0x0E
TIMER_VECTOR = 0xEC
PF_ENTRY = 0xFFFFFFFF81002000
TIMER_ENTRY = 0xFFFFFFFF81003000
PAGE = 0x40001000
FAULT = PAGE + 0x38

BLUE = "#60A5FA"
ORANGE = "#F59E0B"
GREEN = "#4ADE80"
RED = "#F87171"
PURPLE = "#A78BFA"
WHITE = "#E5E7EB"
MUTED = "#AAB7C4"
BG = "#000000"

def hx(value, width=16):
    return f"0x{value:0{width}X}"

@dataclass(frozen=True)
class Panel:
    title: str
    lines: Tuple[str, ...]
    color: str = BLUE
    active: Tuple[int, ...] = ()
    code: bool = False

@dataclass(frozen=True)
class Beat:
    stage: int
    left: Panel
    right: Panel
    link: str
    caption: str
    seconds: float = 5.0
    reverse: bool = False

def p(title, lines, color=BLUE, active=(), code=False):
    return Panel(title, tuple(lines), color, tuple(active), code)

PF_PROGRAM = (
    "00401000  movabs rbx, 0x40001038",
    "0040100A  mov rax, [rbx]",
    "0040100D  ; следующая команда",
)
TIMER_PROGRAM = (
    "00401000  mov eax, 1",
    "00401005  add eax, 2",
    "00401008  ; следующая команда",
)
PF_CODE = (
    "pf_entry:  ; 0xFFFFFFFF81002000",
    "    PUSH_GPRS",
    "    mov rdi, cr2",
    "    mov rsi, [rsp + 0x78]",
    "    mov r12, rsp",
    "    and rsp, -16",
    "    cld",
    "    call pf_dispatch",
    "    mov rsp, r12",
    "    test eax, eax",
    "    jnz fatal",
)
PF_EXIT = (
    "    POP_GPRS",
    "    add rsp, 8",
    "    iretq",
    "fatal:",
    "    jmp terminate_current",
)
TIMER_CODE = (
    "timer_entry: ; 0xFFFFFFFF81003000",
    "    PUSH_GPRS",
    "    mov r12, rsp",
    "    and rsp, -16",
    "    cld",
    "    call timer_tick",
    "    mov rsp, r12",
    "    POP_GPRS",
    "    iretq",
)

def idt_table(vector, label):
    addr = BASE + vector * 16
    return p("ТАБЛИЦА ДЕСКРИПТОРОВ ПРЕРЫВАНИЙ (IDT)", (
        f"IDTR.base = {hx(BASE)}",
        "IDTR.limit = 0x0FFF (4096 байт - 1)",
        "Размер дескриптора: 16 байт",
        "Вектор  Смещение от базы",
        f"0x{vector-1:02X}    +0x{(vector-1)*16:03X}",
        f"0x{vector:02X}    +0x{vector*16:03X}   {label}",
        f"0x{vector+1:02X}    +0x{(vector+1)*16:03X}",
        "Адрес записи = база + вектор × 16",
        f"= {hx(addr)}",
        "Это адрес дескриптора, не кода.",
    ), ORANGE, (5, 8), True)

def gate(vector, entry, label):
    return p(f"ДЕСКРИПТОР 0x{vector:02X} → {label}", (
        f"Адрес записи: {hx(BASE + vector*16)}",
        "64-битный interrupt gate",
        "P=1 · DPL=0 · IST=0 · тип=0xE",
        "Selector = 0x0008 (сегмент кода ядра)",
        f"offset[15:0]  = 0x{entry & 0xffff:04X}",
        f"offset[31:16] = 0x{(entry >> 16) & 0xffff:04X}",
        f"offset[63:32] = 0x{entry >> 32:08X}",
        "CPU объединяет 3 части offset:",
        f"RIP ← {hx(entry)}",
        "По этому адресу начинается обработчик.",
    ), GREEN, (4,5,6,8), True)

def cpu_frame(pf):
    return p("АППАРАТНО СОХРАНЁННЫЙ КОНТЕКСТ", (
        "CPL 3 → 0; стек ядра из TSS.RSP0",
        "Кадр: от RSP к старшим адресам",
        *(("RSP+0x00  error code = 0x04",) if pf else ()),
        f"RSP+0x{8 if pf else 0:02X}  RIP = 0x004010{'0A' if pf else '05'}",
        f"RSP+0x{16 if pf else 8:02X}  CS",
        f"RSP+0x{24 if pf else 16:02X}  RFLAGS",
        f"RSP+0x{32 if pf else 24:02X}  старый RSP",
        f"RSP+0x{40 if pf else 32:02X}  SS",
        "Interrupt gate сбрасывает IF.",
        "Общие регистры сохраняет код ОС.",
    ), ORANGE, (2,3) if pf else (2,), True)

def saved_frame(pf):
    return p("СТЕК ПОСЛЕ PUSH_GPRS", (
        "Макрос: PUSH RAX, PUSH RBX, ...",
        "Последняя команда: PUSH R15",
        "RSP  →  сохранённый R15",
        "RSP+0x08  R14",
        "          ...",
        "RSP+0x70  RAX",
        "15 × 8 = 0x78 байт регистров",
        *(("RSP+0x78  error code = 0x04", "RSP+0x80  RIP = 0x0040100A") if pf
          else ("RSP+0x78  RIP = 0x00401005",)),
        "Ниже — остальная часть кадра CPU.",
    ), ORANGE, (2,6,7), True)

PF_BEATS = (
    Beat(0, p("ПРОГРАММА · USER MODE", PF_PROGRAM, BLUE, (0,), True),
         p("РЕГИСТРЫ И ВИРТУАЛЬНАЯ ПАМЯТЬ", (
             "RIP = 0x00401000", "RBX ← 0x0000000040001038",
             "Виртуальная страница (4 КиБ):", "0x40001000 — 0x40001FFF",
             "Адрес внутри страницы +0x38", "RAX пока не меняется.",
         ), BLUE, (1,4)), "MOV → RBX", "Сначала процессор записывает адрес в RBX. Обращения к памяти ещё нет."),
    Beat(0, p("ПРОГРАММА · USER MODE", PF_PROGRAM, BLUE, (1,), True),
         p("MMU / ТАБЛИЦЫ СТРАНИЦ", (
             "Чтение 8 байт по адресу [RBX]",
             "Линейный адрес: 0x40001038",
             "База страницы: 0x40001000",
             "Смещение внутри страницы: 0x38",
             "Отображение отсутствует: P = 0",
             "Физический адрес не получен.",
             "CPU формирует исключение #PF.",
         ), RED, (4,6)), "MMU", "MOV не завершена: RAX не получает значение; процессор формирует вектор 14 (0x0E)."),
    Beat(1, p("CPU · ИСКЛЮЧЕНИЕ #PF", (
             "Вектор = 14 = 0x0E", "CR2 ← 0x0000000040001038",
             "CR2 — линейный адрес обращения.",
             "Error code = 0x04 = 0b00100",
             "P=0: страница отсутствует",
             "W/R=0: чтение", "U/S=1: user mode",
             "Код ошибки положит CPU в стек.",
             "RIP для возврата = 0x0040100A",
         ), ORANGE, (1,3,8), True),
         idt_table(PF_VECTOR, "#PF"), "0x0E", "CR2 и код ошибки описывают причину #PF. Вектор выбирает дескриптор IDT."),
    Beat(1, idt_table(PF_VECTOR, "#PF"), gate(PF_VECTOR, PF_ENTRY, "#PF"),
         "16 × 14", "Запись IDT по адресу 0xFFFFFFFF820000E0 хранит адрес точки входа, а не сам код."),
    Beat(2, gate(PF_VECTOR, PF_ENTRY, "#PF"), cpu_frame(True),
         "CPU", "CPU переключается на стек ядра, сохраняет контекст и передаёт управление по адресу из gate."),
    Beat(2, p("КОД ПО АДРЕСУ 0xFFFFFFFF81002000", PF_CODE, GREEN, (0,1), True),
         saved_frame(True), "PUSH", "Вход в обработчик: PUSH_GPRS сохраняет 15 общих регистров (120 байт)."),
    Beat(2, p("КОД ПО АДРЕСУ 0xFFFFFFFF81002000", PF_CODE, GREEN, (2,3), True),
         p("АРГУМЕНТЫ ДЛЯ ОС", (
             "RDI ← CR2 = 0x40001038",
             "RSI ← [RSP + 0x78] = 0x04",
             "0x78 = 15 × 8 = 120 байт",
             "Код ошибки лежит за PUSH_GPRS.",
             "RDI: адрес; RSI: причина ошибки.",
         ), PURPLE, (0,1,2), True), "MOV", "Обработчик читает CR2 и аппаратный код ошибки, не смешивая их с адресом IDT."),
    Beat(2, p("КОД ПО АДРЕСУ 0xFFFFFFFF81002000", PF_CODE, GREEN, (4,5,6,7,8), True),
         p("pf_dispatch(addr, error) · ЛОГИКА ОС", (
             "R12 хранит исходный RSP.",
             "Стек выравнивается; CLD → DF=0.",
             "ОС проверяет область памяти и права.",
             "Возможно исправить: EAX = 0.",
             "Недопустимый доступ: EAX ≠ 0.",
             "RET возвращает управление к MOV RSP.",
         ), PURPLE, (2,3,4)), "CALL", "Учебная функция ОС возвращает статус: можно ли устранить причину исключения."),
    Beat(3, p("КОД ОБРАБОТЧИКА · ВЕТВЛЕНИЕ", PF_CODE[-2:] + PF_EXIT, GREEN, (0,1,2,3,4), True),
         p("СЦЕНАРИЙ A · EAX = 0", (
             "ОС отображает допустимую страницу.",
             "P=1; права доступа позволяют чтение.",
             "При необходимости обновляет TLB.",
             "JNZ не срабатывает.",
             "POP_GPRS → регистры восстановлены.",
             "ADD RSP, 8 → удалён код ошибки.",
             "IRETQ → возврат в user mode.",
         ), GREEN, (0,1,6)), "EAX = 0", "Если доступ легален, ОС исправляет отображение; IRETQ восстанавливает сохранённый RIP."),
    Beat(3, p("ПРОГРАММА · USER MODE", PF_PROGRAM, BLUE, (1,2), True),
         p("ПОВТОР ТОЙ ЖЕ MOV", (
             "RIP = 0x0040100A",
             "RBX = 0x40001038",
             "Трансляция и проверка прав успешны.",
             "RAX получает 8 байт из памяти.",
             "RIP → 0x0040100D",
         ), GREEN, (2,3,4)), "IRETQ", "Исключение класса fault: команда повторяется с прежнего RIP, затем программа идёт дальше."),
    Beat(3, p("КОД ОБРАБОТЧИКА · ВЕТВЛЕНИЕ", PF_CODE[-2:] + PF_EXIT, RED, (0,1,5,6), True),
         p("СЦЕНАРИЙ B · EAX ≠ 0", (
             "Адрес вне допустимой области",
             "или доступ нельзя разрешить.",
             "JNZ → fatal.",
             "ОС формирует SIGSEGV (Linux).",
             "При действии по умолчанию",
             "процесс завершается.",
             "Возврата к проблемной MOV нет.",
         ), RED, (2,3,6)), "EAX ≠ 0", "Альтернативный исход той же проверки pf_dispatch: при стандартном действии SIGSEGV процесс завершается."),
)

TIMER_BEATS = (
    Beat(0, p("ПРОГРАММА · USER MODE", TIMER_PROGRAM, BLUE, (0,), True),
         p("CPU · LOCAL APIC TIMER", (
             "RIP = 0x00401000",
             "RFLAGS.IF = 1; приоритет позволяет.",
             "MOV записывает EAX = 1.",
             "Local APIC: счётчик уменьшается.",
             "Следующая команда: 0x00401005",
         ), BLUE, (2,3)), "MOV", "Таймер работает независимо от программы. Прерывание принимается на границе инструкций."),
    Beat(0, p("ПРОГРАММА · USER MODE", TIMER_PROGRAM, BLUE, (1,), True),
         p("LOCAL APIC TIMER · СОБЫТИЕ", (
             "Счётчик достигает нуля.",
             "LVT Timer: вектор = 0xEC (пример).",
             "APIC запрашивает прерывание.",
             "CPU принимает его до выполнения ADD.",
             "EAX = 1; RIP для возврата = 0x00401005.",
         ), ORANGE, (0,1,3)), "IRQ", "Аппаратное прерывание асинхронно: команда MOV завершилась, ADD ещё не выполнялась.", reverse=True),
    Beat(1, p("CPU · ПРИНЯТО ПРЕРЫВАНИЕ", (
             "Вектор = 0xEC = 236",
             "RIP для возврата = 0x00401005",
             "Код ошибки CPU не помещает.",
             "CR2 не используется для таймера.",
             "IF до входа = 1.",
         ), ORANGE, (0,1,2), True),
         idt_table(TIMER_VECTOR, "APIC timer"), "0xEC", "Вектор из Local APIC выбирает 236-ю запись IDT (нумерация с нуля)."),
    Beat(1, idt_table(TIMER_VECTOR, "APIC timer"), gate(TIMER_VECTOR, TIMER_ENTRY, "TIMER"),
         "16 × 236", "Адрес записи 0xFFFFFFFF82000EC0 отличается от адреса кода обработчика."),
    Beat(2, gate(TIMER_VECTOR, TIMER_ENTRY, "TIMER"), cpu_frame(False),
         "CPU", "CPU переключается на стек ядра, формирует кадр возврата без кода ошибки и загружает RIP из gate."),
    Beat(2, p("КОД ПО АДРЕСУ 0xFFFFFFFF81003000", TIMER_CODE, GREEN, (0,1), True),
         saved_frame(False), "PUSH", "PUSH_GPRS сохраняет 15 общих регистров, в том числе RAX с текущим EAX = 1."),
    Beat(2, p("КОД ПО АДРЕСУ 0xFFFFFFFF81003000", TIMER_CODE, GREEN, (2,3,4,5,6), True),
         p("timer_tick() · ЛОГИКА ОС", (
             "R12 хранит исходный RSP.",
             "Стек выравнивается; CLD → DF=0.",
             "ОС обслуживает событие таймера:",
             "учёт времени, таймеры, планирование.",
             "Local APIC получает EOI.",
             "RET → следующая команда обработчика.",
         ), PURPLE, (2,3,4)), "CALL", "EOI сообщает Local APIC о завершении обслуживания. RET возвращает управление обработчику, не программе."),
    Beat(3, p("КОД ПО АДРЕСУ 0xFFFFFFFF81003000", TIMER_CODE, GREEN, (7,8), True),
         p("ВОССТАНОВЛЕНИЕ КОНТЕКСТА", (
             "Восстановлен исходный RSP.",
             "POP_GPRS → EAX снова 1.",
             "Кода ошибки нет: ADD RSP,8 не нужен.",
             "IRETQ возвращает RIP, CS, RFLAGS,",
             "RSP, SS при возврате в user mode.",
             "Сохранённое IF восстанавливается.",
         ), GREEN, (1,2,3)), "IRETQ", "Показан сценарий без переключения на другой процесс: обработчик возвращает исходный контекст."),
    Beat(3, p("ПРОГРАММА · USER MODE", TIMER_PROGRAM, BLUE, (1,2), True),
         p("ПРОДОЛЖЕНИЕ ПРОГРАММЫ", (
             "RIP = 0x00401005",
             "EAX = 1 → ADD EAX, 2 → EAX = 3",
             "RIP → 0x00401008",
             "MOV повторно не выполняется.",
             "Таймер может инициировать новое IRQ.",
         ), GREEN, (1,2,3)), "ADD", "Прерывание класса interrupt: продолжается следующая ещё не выполненная команда, а не предыдущая MOV."),
)
