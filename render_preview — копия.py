"""Optional dependency-light preview of the SAME storyboard (Pillow + FFmpeg).

Not a Manim render. Run: python render_preview.py --output-dir previews
The actual Manim scenes remain page_fault.py / timer_interrupt.py.
"""
from pathlib import Path
import argparse
import subprocess
import tempfile
import textwrap
from PIL import Image, ImageDraw, ImageFont
from interrupt_storyboard import *

W, H = 1280, 720
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
STAGES = ("ПРОГРАММА", "СОБЫТИЕ И IDT", "ОБРАБОТЧИК", "ВОЗВРАТ / ИСХОД")

def font(size, mono=False, bold=False):
    name = ("DejaVuSansMono" if mono else "DejaVuSans") + ("-Bold" if bold else "") + ".ttf"
    path = FONT_DIR/name
    try:
        return ImageFont.truetype(str(path if path.exists() else name), size)
    except OSError:
        return ImageFont.truetype("consola.ttf" if mono else ("arialbd.ttf" if bold else "arial.ttf"), size)

def label(draw, value, xy, size, color=WHITE, width=None, mono=False, bold=False, anchor="mm"):
    f = font(size, mono, bold)
    while width and draw.textlength(value, font=f) > width and size > 9:
        size -= 1
        f = font(size, mono, bold)
    draw.text(xy, value, fill=color, font=f, anchor=anchor)

def draw_panel(draw, data, x):
    w, top, bottom = 562, 138, 555
    draw.rounded_rectangle((x,top,x+w,bottom), radius=12, outline=data.color, width=2)
    label(draw, data.title, (x+w/2,166),25,data.color,width=w-28,bold=True)
    draw.line((x+18,188,x+w-18,188),fill=data.color,width=1)
    n = len(data.lines)
    step = min(40, 307/max(1,n-1))
    for i, line in enumerate(data.lines):
        y = 216+i*step
        active = i in data.active
        if active:
            # Dark tinted highlight preserves black background.
            c = tuple(int(data.color[j:j+2],16)//8 for j in (1,3,5))
            draw.rounded_rectangle((x+9,y-17,x+w-9,y+17),radius=5,fill=c)
        label(draw,line,(x+23,y),22,data.color if active else WHITE,
              width=w-46,mono=data.code,bold=active,anchor="lm")

def frame(title, subtitle, beat, arrow_progress=1):
    img=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(img)
    label(d,title,(640,31),34,bold=True,width=1210)
    label(d,subtitle,(640,72),20,MUTED,width=1210)
    for i,name in enumerate(STAGES):
        x=180+i*307
        color=ORANGE if i==beat.stage else (GREEN if i<beat.stage else MUTED)
        label(d,name,(x,103),20,color,bold=i==beat.stage,width=280)
        d.line((x-137,121,x+137,121),fill=color,width=3 if i==beat.stage else 1)
    draw_panel(d,beat.left,25)
    draw_panel(d,beat.right,693)
    color=beat.right.color
    start=680 if beat.reverse else 600
    direction=-1 if beat.reverse else 1
    tip=start+direction*80*arrow_progress
    d.line((start,338,tip,338),fill=color,width=4)
    if arrow_progress>.15:
        d.polygon([(tip,338),(tip-13*direction,329),(tip-13*direction,347)],fill=color)
    label(d,beat.link,(640,363),18,color,width=95,mono=True,bold=True)
    lines=textwrap.wrap(beat.caption,width=106)
    for i,line in enumerate(lines):
        label(d,line,(640,590+i*29),23,WHITE,width=1210)
    label(d,"Учебная модель x86-64 · условные адреса · не листинг ядра Linux",
          (640,687),18,MUTED,width=1210)
    return img

def render(title, subtitle, beats, out):
    out=Path(out).resolve()
    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp)
        manifest=[]
        prev=None
        idx=0
        def append(img,duration):
            nonlocal idx
            file=temp/f"frame_{idx:04}.png"; idx+=1
            img.save(file)
            manifest.extend([f"file '{file.as_posix()}'",f"duration {duration:.6f}"])
        for beat in beats:
            initial=frame(title,subtitle,beat,0)
            if prev:
                for i in range(1,7):
                    append(Image.blend(prev,initial,i/6),1/24)
            for i in range(1,9):
                append(frame(title,subtitle,beat,i/8),1/24)
            prev=frame(title,subtitle,beat)
            append(prev,beat.seconds)
        manifest.append(manifest[-2])
        file=temp/"concat.txt"; file.write_text("\n".join(manifest)+"\n",encoding="utf-8")
        subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(file),
                        "-vf","fps=24","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",
                        "-movflags","+faststart",str(out)],check=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="previews")
    args=parser.parse_args()
    output=Path(args.output_dir); output.mkdir(parents=True,exist_ok=True)
    render("PAGE FAULT — ИСКЛЮЧЕНИЕ ПРОЦЕССОРА",
           "x86-64 · исключение #PF · вектор 14 (0x0E) · чтение памяти",
           PF_BEATS,output/"PageFault_preview.mp4")
    render("АППАРАТНОЕ ПРЕРЫВАНИЕ ОТ ТАЙМЕРА",
           "x86-64 · Local APIC Timer · вектор 0xEC (пример конфигурации)",
           TIMER_BEATS,output/"TimerInterrupt_preview.mp4")

if __name__=="__main__":
    main()
