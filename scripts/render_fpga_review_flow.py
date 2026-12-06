from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "fpga-review-flow.gif"
WIDTH, HEIGHT = 1000, 340
TILE_WIDTH, TILE_HEIGHT = 142, 56
NODES = ["Verilog IP", "Avalon-MM", "Platform", "Nios II C", "PIO / Timer", "DMA / HEX"]

COLORS = {
    "background": (14, 24, 39),
    "panel": (17, 35, 56),
    "active": (29, 73, 110),
    "outline": (90, 154, 201),
    "text": (246, 248, 255),
    "muted": (190, 208, 225),
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


FONT_TITLE = font(27, True)
FONT_SUB = font(17)
FONT_LABEL = font(22, True)
FONT_SMALL = font(15)


def center_text(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, fnt: ImageFont.FreeTypeFont) -> None:
    left, top, right, bottom = box
    bbox = draw.textbbox((0, 0), text, font=fnt)
    x = (left + right - bbox[0] - bbox[2]) / 2
    y = (top + bottom - bbox[1] - bbox[3]) / 2
    draw.text((x, y), text, font=fnt, fill=COLORS["text"])


def frame(index: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), COLORS["background"])
    draw = ImageDraw.Draw(image)
    draw.text((33, 32), "FPGA and SoPC Review Labs", font=FONT_TITLE, fill=COLORS["text"])
    draw.text((33, 75), "DE10-Standard coursework with Quartus Prime and Platform Designer",
              font=FONT_SUB, fill=COLORS["muted"])

    for step, label in enumerate(NODES):
        left = 31 + step * 159
        tile = (left, 130, left + TILE_WIDTH, 130 + TILE_HEIGHT)
        fill = COLORS["active"] if step == index else COLORS["panel"]
        draw.rounded_rectangle(tile, radius=12, fill=fill, outline=COLORS["outline"], width=2)
        center_text(draw, tile, label, FONT_LABEL)

    draw.text((33, 235), "Source files include Verilog, Qsys, Nios II C, and Typst.",
              font=FONT_SUB, fill=COLORS["text"])
    draw.text((33, 273), "See the release for the compiled review and the source archive.",
              font=FONT_SMALL, fill=COLORS["muted"])
    return image


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    frames = [frame(i) for i in range(len(NODES))]
    palette = frames[0].quantize(colors=256)
    indexed = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in frames]
    indexed[0].save(OUT, save_all=True, append_images=indexed[1:], duration=640, loop=0,
                    optimize=False)
    print(OUT)


if __name__ == "__main__":
    main()
