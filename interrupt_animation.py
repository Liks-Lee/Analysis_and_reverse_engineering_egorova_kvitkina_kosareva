"""Manim renderer for the shared x86-64 teaching storyboard."""
from manim import *
import textwrap
from interrupt_storyboard import BG, WHITE, MUTED, BLUE, ORANGE, GREEN

try:
    from manimpango import list_fonts
    _fonts = set(list_fonts())
except Exception:
    _fonts = set()

SANS = next((f for f in ("Arial", "DejaVu Sans", "Noto Sans") if f in _fonts), "sans-serif")
MONO = next((f for f in ("Consolas", "DejaVu Sans Mono", "Liberation Mono") if f in _fonts), "monospace")
STAGES = ("ПРОГРАММА", "СОБЫТИЕ И IDT", "ОБРАБОТЧИК", "ВОЗВРАТ / ИСХОД")

def txt(value, size=24, color=WHITE, mono=False, bold=False, width=None):
    obj = Text(value, font=MONO if mono else SANS, font_size=size,
               color=color, weight="BOLD" if bold else "NORMAL")
    if width and obj.width > width:
        obj.scale_to_fit_width(width)
    return obj

def panel(data, x):
    box = RoundedRectangle(width=6.25, height=4.66,
        corner_radius=.12, stroke_color=data.color, stroke_width=2.4,
        fill_opacity=0).move_to([x, -.15, 0])
    heading = txt(data.title, 24, data.color, bold=True, width=5.85)
    heading.move_to([x, 1.90, 0])
    rule = Line([x-2.9, 1.64, 0], [x+2.9, 1.64, 0],
                color=data.color, stroke_width=1, stroke_opacity=.55)
    rows = VGroup()
    step = min(.48, 3.43/max(1, len(data.lines)-1))
    start = 1.31
    for i, value in enumerate(data.lines):
        y = start-i*step
        selected = i in data.active
        line = txt(value, 23, WHITE if not selected else data.color,
                   mono=data.code, bold=selected, width=5.64)
        line.move_to([x-2.76, y, 0], aligned_edge=LEFT)
        if selected:
            mark = RoundedRectangle(width=5.92, height=min(.37, step*.91),
                      corner_radius=.05, fill_color=data.color, fill_opacity=.10,
                      stroke_width=0).move_to([x,y,0])
            rows.add(VGroup(mark, line))
        else:
            rows.add(VGroup(line))
    return VGroup(box, heading, rule, rows)

class InterruptStoryboard(Scene):
    """Subclasses supply TITLE, SUBTITLE and BEATS; no privileged execution."""
    def stage_bar(self, selected):
        result = VGroup()
        for idx, name in enumerate(STAGES):
            x = -5.10 + idx*3.4
            color = ORANGE if idx == selected else (GREEN if idx < selected else MUTED)
            tag = txt(name, 19, color, bold=idx == selected, width=2.94)
            tag.move_to([x, 2.82, 0])
            stripe = Line([x-1.45,2.59,0], [x+1.45,2.59,0],
                          stroke_width=3 if idx == selected else 1, color=color)
            result.add(VGroup(tag,stripe))
        return result

    def construct(self):
        self.camera.background_color = BG
        title = txt(self.TITLE, 32, bold=True, width=13.2).move_to([0,3.64,0])
        subtitle = txt(self.SUBTITLE, 18, MUTED, width=13.2).move_to([0,3.22,0])
        self.play(Write(title), Write(subtitle), run_time=.65)
        old = None
        for beat in self.BEATS:
            stages = self.stage_bar(beat.stage)
            left, right = panel(beat.left, -3.73), panel(beat.right, 3.73)
            start, end = ([.57,-.12,0], [-.57,-.12,0]) if beat.reverse else ([-.57,-.12,0], [.57,-.12,0])
            arrow = Arrow(start, end, buff=0,
                          color=beat.right.color, stroke_width=3,
                          max_tip_length_to_length_ratio=.27)
            label = txt(beat.link, 17, beat.right.color, mono=True, bold=True, width=1.1)
            label.move_to([0,-.47,0])
            cap = txt(textwrap.fill(beat.caption, width=100), 22, WHITE, width=13.35).move_to([0,-2.96,0])
            footer = txt("Учебная модель x86-64 · условные адреса · не листинг ядра Linux",
                         17, MUTED, width=13).move_to([0,-3.56,0])
            current = VGroup(stages, left, right, arrow, label, cap, footer)
            if old is None:
                self.play(Create(stages), Create(left), run_time=.65)
                self.play(GrowArrow(arrow), Write(label), Create(right),
                          Write(cap), Write(footer), run_time=.65)
            else:
                # Сохраняем общую схему на экране; выделения и данные
                # меняются вместе с текущей командой.
                self.play(ReplacementTransform(old[0], stages),
                          ReplacementTransform(old[1], left),
                          ReplacementTransform(old[2], right),
                          ReplacementTransform(old[4], label),
                          ReplacementTransform(old[5], cap),
                          ReplacementTransform(old[6], footer),
                          FadeOut(old[3]), run_time=.38)
                self.play(GrowArrow(arrow), run_time=.34)
            old = current
            self.wait(beat.seconds)
        self.wait(.8)
