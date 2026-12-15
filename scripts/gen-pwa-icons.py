#!/usr/bin/env python3
"""
Generator ikon PWA AZANUSA — dari aset resmi DI DALAM repo (reproducible).

Sumber (lihat README "Aset Visual Resmi"):
  - public/assets/azanusa-app-icon.png  -> ikon "any" + apple + favicon (resize murni)
  - public/assets/azanusa-logo-mark.png -> simbol emas resmi (transparansi asli)
                                           dipadukan di atas gradasi teal resmi
                                           untuk ikon MASKABLE (zona aman lingkaran Android)

Menghasilkan public/icons/:
  icon-192.png, icon-512.png, apple-touch-icon.png, favicon-48.png  (ikon resmi apa adanya)
  maskable-512.png, maskable-192.png                                (simbol resmi + padding aman)

Zona aman maskable: lingkaran diameter 80% kanvas (radius 0.4 x sisi).
Simbol dipusatkan dengan jarak piksel terjauh <= 0.38 x sisi (margin ekstra).
Jalankan: python3 scripts/gen-pwa-icons.py
"""
from PIL import Image
import os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "public", "assets")
ICONS = os.path.join(ROOT, "public", "icons")
os.makedirs(ICONS, exist_ok=True)

SRC_ICON = os.path.join(ASSETS, "azanusa-app-icon.png")
SRC_MARK = os.path.join(ASSETS, "azanusa-logo-mark.png")


def save_plain_icon(src: Image.Image, size: int, name: str) -> None:
    """Ikon 'any' = ikon aplikasi resmi, resize murni tanpa perubahan apa pun."""
    out = src.resize((size, size), Image.LANCZOS)
    out.save(os.path.join(ICONS, name))
    print("OK", name, f"{size}x{size}")


def corner_gradient(canvas: int, src: Image.Image) -> Image.Image:
    """Gradasi teal 4-sudut yang diambil dari sudut ikon resmi (palet asli, tanpa
    menemukan warna baru)."""
    a = np.asarray(src)
    m = 60  # blok sudut 60x60 px
    tl = a[:m, :m].reshape(-1, 3).mean(axis=0)
    tr = a[:m, -m:].reshape(-1, 3).mean(axis=0)
    bl = a[-m:, :m].reshape(-1, 3).mean(axis=0)
    br = a[-m:, -m:].reshape(-1, 3).mean(axis=0)

    # gradasi bilinear 4-sudut: u per kolom (1,N,1), v per baris (N,1,1)
    xs = np.arange(canvas, dtype=float)
    u = (xs / (canvas - 1)).reshape(1, canvas, 1)
    v = (xs / (canvas - 1)).reshape(canvas, 1, 1)
    tl3, tr3 = tl.reshape(1, 1, 3), tr.reshape(1, 1, 3)
    bl3, br3 = bl.reshape(1, 1, 3), br.reshape(1, 1, 3)
    top = tl3 * (1 - u) + tr3 * u
    bot = bl3 * (1 - u) + br3 * u
    grad = top * (1 - v) + bot * v
    return Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8))


def build_maskable(src_mark: Image.Image, src_icon: Image.Image, size: int, name: str) -> None:
    """Ikon maskable = simbol emas resmi di tengah gradasi teal resmi.
    Skala dipilih otomatis agar piksel simbol terjauh <= 38% sisi kanvas
    (zona aman maskable Android = 40% sisi)."""
    ma = np.asarray(src_mark)
    alpha = ma[:, :, 3]
    ys, xs = np.nonzero(alpha > 40)
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max(), ys.max()
    mw, mh = bx1 - bx0 + 1, by1 - by0 + 1
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0

    # jarak piksel simbol terjauh dari pusat bbox (dalam piksel mark asli)
    d = np.hypot(xs - cx, ys - cy)
    r_far = float(d.max())

    target = 0.38 * size  # jarak aman yang dituju (dalam piksel kanvas)
    k = target / r_far
    disp_w, disp_h = int(round(mw * k)), int(round(mh * k))
    disp_w = min(disp_w, int(0.66 * size))
    disp_h = min(disp_h, int(0.66 * size))

    canvas = corner_gradient(size, src_icon)
    mark = src_mark.crop((bx0, by0, bx1 + 1, by1 + 1)).resize((disp_w, disp_h), Image.LANCZOS)
    pos = ((size - disp_w) // 2, (size - disp_h) // 2)
    canvas.paste(mark, pos, mark)
    canvas.save(os.path.join(ICONS, name))

    # verifikasi zona aman
    va = np.asarray(canvas)
    # konten = piksel yang jauh berbeda dari gradasi latar pada posisi sama
    grad = np.asarray(corner_gradient(size, src_icon))
    content = np.abs(va.astype(int) - grad.astype(int)).sum(axis=2) > 60
    cys, cxs = np.nonzero(content)
    cd = np.hypot(cxs - size / 2.0, cys - size / 2.0)
    safe = 0.4 * size
    status = "AMAN" if cd.max() <= safe else "MELEBIHI ZONA AMAN!"
    print(
        f"OK {name} {size}x{size} — simbol {disp_w}x{disp_h} "
        f"(jarak terjauh {cd.max():.0f}px / zona aman {safe:.0f}px) {status}"
    )


def main() -> None:
    src_icon = Image.open(SRC_ICON).convert("RGB")
    src_mark = Image.open(SRC_MARK).convert("RGBA")

    # Ikon "any" — ikon aplikasi resmi, tidak diubah
    save_plain_icon(src_icon, 512, "icon-512.png")
    save_plain_icon(src_icon, 192, "icon-192.png")
    save_plain_icon(src_icon, 180, "apple-touch-icon.png")
    save_plain_icon(src_icon, 48, "favicon-48.png")

    # Ikon maskable — simbol resmi + zona aman lingkaran Android
    build_maskable(src_mark, src_icon, 512, "maskable-512.png")
    build_maskable(src_mark, src_icon, 192, "maskable-192.png")

    print("Selesai. Ikon berada di public/icons/")


if __name__ == "__main__":
    main()
