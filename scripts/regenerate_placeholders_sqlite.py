#!/usr/bin/env python3
import sqlite3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse


def find_product_table(conn):
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%product%';")
    rows = [r[0] for r in cur.fetchall()]
    # Prefer tables that explicitly end with '_product' or contain '_product'
    priority = [t for t in rows if t.lower().endswith('_product') or '_product' in t.lower()]
    candidates = priority or rows
    for t in candidates:
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = [r[1] for r in cur.fetchall()]
        if 'image' in cols and 'name' in cols:
            return t
    return None


def find_category_table(conn):
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%category%';")
    rows = [r[0] for r in cur.fetchall()]
    for t in rows:
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = [r[1] for r in cur.fetchall()]
        if 'name' in cols:
            return t
    return None


def generate_placeholder(path: Path, title: str, subtitle: str = ''):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return path
    width, height = 900, 900
    image = Image.new('RGB', (width, height), '#111827')
    draw = ImageDraw.Draw(image)

    hue = sum(ord(c) for c in title) % 360
    for y in range(height):
        blend = y / height
        r = int(15 + (blend * 120))
        g = int((hue * 0.35 + 30 + blend * 90) % 256)
        b = int((hue + 80 + blend * 110) % 256)
        draw.line((0, y, width, y), fill=(r, g, b))

    draw.rounded_rectangle((40, 40, width - 40, height - 40), radius=40, fill=(255, 255, 255, 25))

    try:
        title_font = ImageFont.truetype('DejaVuSans-Bold.ttf', 42)
        body_font = ImageFont.truetype('DejaVuSans.ttf', 22)
    except OSError:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()

    lines = [title[:28]]
    if subtitle:
        lines.append(subtitle[:28])

    text_y = 320
    for idx, line in enumerate(lines):
        font = title_font if idx == 0 else body_font
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        draw.text(((width - text_width) / 2, text_y), line, fill='white', font=font)
        text_y += 60

    image.save(path, format='PNG')
    return path


def main(db_path, media_root):
    conn = sqlite3.connect(db_path)
    prod_table = find_product_table(conn)
    cat_table = find_category_table(conn)
    if not prod_table:
        print('Product table not found in DB')
        return

    cur = conn.cursor()
    # Get columns for product table to identify names
    cur.execute(f"PRAGMA table_info('{prod_table}')")
    cols = [r[1] for r in cur.fetchall()]
    col_idx = {name: i for i, name in enumerate(cols)}

    sql = f"SELECT rowid, * FROM {prod_table}"
    cur.execute(sql)
    rows = cur.fetchall()
    print(f'Found {len(rows)} rows in {prod_table}')
    created = 0
    for r in rows:
        # row layout: rowid, col1, col2... find name and image and category_id
        # map by col names
        rowdict = {}
        for i, name in enumerate(cols, start=1):
            rowdict[name] = r[i]

        prod_id = r[0]
        name = rowdict.get('name') or rowdict.get('title') or f'product-{prod_id}'
        image_field = rowdict.get('image')
        category_id = rowdict.get('category_id') or rowdict.get('category')

        # check if image exists and file present
        needs = False
        if not image_field:
            needs = True
        else:
            img_path = Path(media_root) / image_field
            if not img_path.exists():
                needs = True

        if not needs:
            continue

        # get category name
        cat_name = ''
        if category_id and cat_table:
            cur.execute(f"SELECT name FROM {cat_table} WHERE rowid=?", (category_id,))
            rcat = cur.fetchone()
            if rcat:
                cat_name = rcat[0]

        filename = f"{slugify(name)}.png"
        rel = Path('products') / filename
        out_path = Path(media_root) / rel
        generate_placeholder(out_path, name, cat_name)

        # update DB image column
        cur.execute(f"UPDATE {prod_table} SET image=? WHERE rowid=?", (rel.as_posix(), prod_id))
        created += 1

    conn.commit()
    conn.close()
    print(f'Placeholders created/assigned: {created}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db.sqlite3')
    parser.add_argument('--media', default='media')
    args = parser.parse_args()
    from django.utils.text import slugify
    main(args.db, args.media)
