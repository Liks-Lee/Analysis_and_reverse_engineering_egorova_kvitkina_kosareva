"""Анимация аппаратного прерывания Local APIC Timer в x86-64."""
from interrupt_animation import InterruptStoryboard
from interrupt_storyboard import TIMER_BEATS


class TimerInterruptScene(InterruptStoryboard):
    TITLE = "АППАРАТНОЕ ПРЕРЫВАНИЕ ОТ ТАЙМЕРА"
    SUBTITLE = "x86-64 · Local APIC Timer · вектор 0xEC (пример конфигурации)"
    BEATS = TIMER_BEATS
