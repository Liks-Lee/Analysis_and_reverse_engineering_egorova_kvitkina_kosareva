"""Анимация исключения Page Fault в 64-битном режиме."""
from interrupt_animation import InterruptStoryboard
from interrupt_storyboard import PF_BEATS


class PageFaultScene(InterruptStoryboard):
    TITLE = "PAGE FAULT — ИСКЛЮЧЕНИЕ ПРОЦЕССОРА"
    SUBTITLE = "x86-64 · исключение #PF · вектор 14 (0x0E) · чтение памяти"
    BEATS = PF_BEATS
