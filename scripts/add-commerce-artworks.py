"""Append PDF works as lossless, high-resolution page images for the site reader."""
from pathlib import Path
import json
from shutil import copyfile
import pymupdf
from PIL import Image

root = Path(__file__).resolve().parents[1]
manifest = root / 'app/artworks.ts'
works = json.loads(manifest.read_text(encoding='utf-8').removeprefix('export const projects = ').strip().removesuffix(';'))[:6]
out = root / 'public/assets/works-202612'
out.mkdir(parents=True, exist_ok=True)
sources = [
    ('SKICAT产品图册', 'C:/Users/Lenovo/Desktop/作品集/大三下/爆炸贴/SKICAT品牌VI方案_01.png'),
    ('蓝牙耳机电商图', 'C:/Users/Lenovo/Desktop/电商测试题/试稿/测试一.png'),
]
for index, (title, cover_source) in enumerate(sources, 7):
    cover = Image.open(cover_source).convert('RGB')
    if index == 7:
        cover_name = '07-cover-mountain.png'
        copyfile(cover_source, out / cover_name)
    else:
        cover_name = f'{index:02}-cover.webp'
        cover.save(out / cover_name, 'WEBP', lossless=True, method=4)
    pdf = pymupdf.open(Path('C:/Users/Lenovo/Desktop/新建文件夹/电商视觉向') / f'{title}.pdf')
    tiles = []
    for n, page in enumerate(pdf, 1):
        pix = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False)
        image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        name = f'{index:02}-page-{n:02}.webp'
        image.save(out / name, 'WEBP', lossless=True, method=4)
        # Verify encoded images retain every rendered pixel and native page proportions.
        with Image.open(out / name) as encoded:
            assert encoded.size == image.size
            assert encoded.tobytes() == image.tobytes()
        assert (out / name).stat().st_size < 25 * 1024 * 1024
        tiles.append(dict(src='/assets/works-202612/' + name, width=pix.width, height=pix.height))
    works.append(dict(index=f'{index:02}', title=title, image='/assets/works-202612/' + cover_name,
                      width=cover.width, height=cover.height, tiles=tiles, accent='#d7ff59'))
    print(f'Work {index}: {len(tiles)} complete pages, lossless pixels verified', flush=True)
manifest.write_text('export const projects = ' + json.dumps(works, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
