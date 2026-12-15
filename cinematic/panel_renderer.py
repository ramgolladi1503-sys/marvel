"""Deterministic 2D editorial framing. This does not synthesize new viewpoints."""
import math
from PIL import Image, ImageOps

PHASES = ('establish', 'approach', 'hold')

def crop_box(size, phase, focus, config):
    if phase not in PHASES or len(focus) != 2:
        raise ValueError('Invalid phase or focus')
    x, y = focus
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= 1
               for v in (x, y)):
        raise ValueError('Focus must be finite normalized coordinates')
    w, h = size
    scale = config['scales'][phase]
    if w < 1 or h < 1 or not math.isfinite(scale) or scale < 1:
        raise ValueError('Invalid source dimensions or scale')
    cw, ch = max(1, round(w / scale)), max(1, round(h / scale))
    left = min(max(0, round(x * w - cw / 2)), w - cw)
    top = min(max(0, round(y * h - ch / 2)), h - ch)
    return left, top, left + cw, top + ch

def render_frame(image, phase, focus, config):
    width, height = config['width'], config['height']
    if not isinstance(width, int) or not isinstance(height, int) or min(width, height) < 1:
        raise ValueError('Invalid output dimensions')
    cropped = image.convert('RGB').crop(crop_box(image.size, phase, focus, config))
    fitted = ImageOps.contain(cropped, (width, height), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (width, height), config['background'])
    canvas.paste(fitted, ((width - fitted.width) // 2, (height - fitted.height) // 2))
    return canvas
