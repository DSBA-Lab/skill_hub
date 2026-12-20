"""Safe editing operations for existing decks (keeps user edits and comments) — any project.

Typical flow:
    bk = backup(deck, '조건차이추가전')                # copy before touching anything
    prs = Presentation(bk)                              # edit the backup copy in memory
    ... set_lines / clone_slide / move_slide / remap_page_refs / renumber_pages / set_sections ...
    fix_table_ids(prs); prs.save(scratch_out)
    python check_deck.py scratch_out ; render + look
    install(scratch_out, deck, bk)                      # refuses if deck changed since the backup
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import html
import random
import re
import shutil
import uuid
from copy import deepcopy
from pathlib import Path

from lxml import etree
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.parts.chart import ChartPart
from pptx.parts.embeddedpackage import EmbeddedXlsxPart
from pptx.parts.image import ImagePart
from pptx.util import Inches

P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
A16 = 'http://schemas.microsoft.com/office/drawing/2014/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
SECTION_URI = '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}'
REF = re.compile(r'(?<![–\-\d])(\d+(?:\s*·\s*\d+)*)(\s*쪽)')
RANGE_REF = re.compile(r'(\d+)(\s*[–-]\s*)(\d+)(\s*쪽)')
# A page reference preceded by one of these (within the same text run) points into another document
# (e.g. "10/29 통합 자료 36쪽", "원그림 46쪽") and must not be renumbered.
EXTERNAL_REF = re.compile(r'(\d{1,2}/\d{1,2}[^쪽]{0,30}|자료[^쪽]{0,12}|원그림[^쪽]{0,8}|문서[^쪽]{0,12}|PDF[^쪽]{0,12})$')


# ---------------- files ----------------

def _md5(path) -> str:
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def backup(deck, desc: str) -> Path:
    """'<stem>_<desc>백업_YYYYMMDD.pptx' next to the deck (never overwrites an existing backup)."""
    deck = Path(deck)
    out = deck.with_name(f'{deck.stem}_{desc}백업_{_dt.date.today():%Y%m%d}.pptx')
    if not out.exists():
        shutil.copy2(deck, out)
    return out


def install(built, deck, backup_path) -> None:
    """Copy the built file over the deck only if the deck is unchanged since the backup."""
    if _md5(deck) != _md5(backup_path):
        raise SystemExit(f'STOP: {Path(deck).name} changed after the backup — merge the new edits first.')
    shutil.copy2(built, deck)


# ---------------- text ----------------

def shape(slide, name):
    return next(sh for sh in slide.shapes if sh.name == name)


def title_of(slide) -> str:
    return next((sh.text_frame.text.split('\n')[0] for sh in slide.shapes if sh.has_text_frame
                 and Inches(.55) <= sh.top < Inches(1.15) and sh.left < Inches(1)), '')


def set_lines(tf, lines) -> None:
    """Replace a text frame's paragraphs, keeping the first paragraph/run formatting."""
    lines = [lines] if isinstance(lines, str) else list(lines)
    paras = tf.paragraphs
    tmpl = deepcopy(paras[0]._p)
    for p in paras[1:]:
        p._p.getparent().remove(p._p)
    prev = paras[0]._p
    for _ in lines[1:]:
        el = deepcopy(tmpl)
        prev.addnext(el)
        prev = el
    for p, line in zip(tf.paragraphs, lines):
        runs = p.runs
        if not runs:
            p.add_run().text = line
            continue
        runs[0].text = line
        for r in runs[1:]:
            r._r.getparent().remove(r._r)


def sub_text(slide, pattern, repl) -> int:
    n = 0
    for t in slide._element.iter(qn('a:t')):
        if t.text:
            new, k = re.subn(pattern, repl, t.text)
            if k:
                t.text, n = new, n + k
    return n


# ---------------- slides ----------------

def _remap_rids(root, rid_map):
    for el in root.iter():
        for k, v in list(el.attrib.items()):
            if k.startswith('{%s}' % R_NS) and v in rid_map:
                el.set(k, rid_map[v])


def copy_slide(dest, src_slide, image_cache=None):
    """Copy a slide from another deck with the same master (images, charts+xlsx, notes)."""
    image_cache = {} if image_cache is None else image_cache
    pkg = dest.part.package
    if not image_cache:
        for part in pkg.iter_parts():
            if isinstance(part, ImagePart):
                image_cache[hashlib.sha1(part.blob).hexdigest()] = part
    layout = next(l for l in dest.slide_layouts if l.name == src_slide.slide_layout.name)
    new = dest.slides.add_slide(layout)
    rid_map = {}
    for rid, rel in src_slide.part.rels.items():
        if rel.reltype in (RT.SLIDE_LAYOUT, RT.NOTES_SLIDE) or 'comment' in rel.reltype:
            continue
        if rel.is_external:
            rid_map[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        elif rel.reltype == RT.IMAGE:
            key = hashlib.sha1(rel.target_part.blob).hexdigest()
            if key not in image_cache:
                name = pkg.next_partname(f'/ppt/media/image%d.{rel.target_part.partname.ext}')
                image_cache[key] = ImagePart(name, rel.target_part.content_type, pkg, rel.target_part.blob)
            rid_map[rid] = new.part.relate_to(image_cache[key], rel.reltype)
        elif rel.reltype == RT.CHART:
            chart = ChartPart.load(pkg.next_partname(ChartPart.partname_template),
                                   rel.target_part.content_type, pkg, rel.target_part.blob)
            sub = {r2: chart.relate_to(EmbeddedXlsxPart.new(rel2.target_part.blob, pkg), rel2.reltype)
                   for r2, rel2 in rel.target_part.rels.items()}
            _remap_rids(chart._element, sub)
            rid_map[rid] = new.part.relate_to(chart, rel.reltype)
        else:
            raise ValueError(f'unsupported relationship {rel.reltype}')
    el = new._element
    for child in list(el):
        el.remove(child)
    for child in src_slide._element:
        el.append(deepcopy(child))
    _remap_rids(el, rid_map)
    new.__dict__.pop('shapes', None)          # python-pptx caches the old spTree
    new.__dict__.pop('placeholders', None)
    if src_slide.has_notes_slide:
        new.notes_slide.notes_text_frame.text = src_slide.notes_slide.notes_text_frame.text
    return new


def clone_slide(prs, slide):
    """Duplicate a slide inside the same deck (appended at the end; use move_slide)."""
    return copy_slide(prs, slide)


def move_slide(prs, slide, position: int) -> None:
    """Move `slide` to 1-based `position`."""
    ids = prs.slides._sldIdLst
    el = next(e for e in ids if int(e.get('id')) == slide.slide_id)
    ids.remove(el)
    ids.insert(position - 1, el)


def reorder(prs, slides_in_order) -> None:
    sid = [s.slide_id for s in slides_in_order]
    ids = prs.slides._sldIdLst
    by_id = {int(e.get('id')): e for e in ids}
    for e in list(ids):
        ids.remove(e)
    for i in sid:
        ids.append(by_id[i])


def add_table_column(frame, copy_from=-1) -> None:
    """Add a column by copying one, with a fresh a16:colId (duplicate colIds show as an empty column)."""
    tbl = frame._element.graphic.graphicData.tbl
    grid = tbl.find(qn('a:tblGrid'))
    cols = grid.findall(qn('a:gridCol'))
    total = sum(int(c.get('w')) for c in cols)
    grid.append(deepcopy(cols[copy_from]))
    for tr in tbl.findall(qn('a:tr')):
        tr.append(deepcopy(tr.findall(qn('a:tc'))[copy_from]))
    cols = grid.findall(qn('a:gridCol'))          # keep the table width: rescale all columns
    new_total = sum(int(c.get('w')) for c in cols)
    for c in cols:
        c.set('w', str(int(int(c.get('w')) * total / new_total)))
    fix_table_ids_in(tbl)


def add_table_row(frame, copy_from=1, before=None) -> None:
    tbl = frame._element.graphic.graphicData.tbl
    trs = tbl.findall(qn('a:tr'))
    new = deepcopy(trs[copy_from])
    (trs[before].addprevious if before is not None else trs[-1].addnext)(new)
    fix_table_ids_in(tbl)


def fix_table_ids_in(tbl) -> int:
    rng, n = random.Random(), 0
    for tag in ('colId', 'rowId'):
        seen = set()
        for el in tbl.iter('{%s}%s' % (A16, tag)):
            if el.get('val') in seen:
                el.set('val', str(rng.randint(10 ** 9, 4 * 10 ** 9)))
                n += 1
            seen.add(el.get('val'))
    return n


def fix_table_ids(prs) -> int:
    return sum(fix_table_ids_in(t) for s in prs.slides for t in s._element.iter(qn('a:tbl')))


# ---------------- page numbers, references, sections ----------------

def page_box(slide):
    return next((sh for sh in slide.shapes if sh.has_text_frame and sh.top > Inches(6.9)
                 and sh.left > Inches(9) and re.fullmatch(r'\s*[A-Z]?-?\d*\s*', sh.text_frame.text)), None)


def renumber_pages(prs, main_last: int, appendix_letters: dict | None = None) -> None:
    """Main pages 2..main_last get their position; appendix slides get '<letter>-<k>' per part.
    appendix_letters: {slide_id: 'A'} (defaults to the existing letter on each appendix slide)."""
    count = {}
    for i, s in enumerate(prs.slides, 1):
        box = page_box(s)
        if box is None or i == 1:
            continue
        if i <= main_last:
            set_lines(box.text_frame, str(i))
        else:
            letter = (appendix_letters or {}).get(s.slide_id) or box.text_frame.text.strip().split('-')[0] or 'A'
            count[letter] = count.get(letter, 0) + 1
            set_lines(box.text_frame, f'{letter}-{count[letter]}')


def remap_page_refs(prs, mapping, *, external=EXTERNAL_REF) -> int:
    """Rewrite 'N쪽', 'a·b쪽', 'N–M쪽' and '쪽' table columns with mapping(old_page) -> new label.
    References that look external (EXTERNAL_REF, e.g. '10/29 통합 자료 36쪽') are left alone; pass
    external=None to rewrite everything. Speaker notes are not touched: fix divider notes by hand."""
    def one(x):
        return str(mapping(int(x)))

    def keep(m):
        return external is not None and external.search(m.string[:m.start()]) is not None
    changed = 0
    for s in prs.slides:
        for t in s._element.iter(qn('a:t')):
            if t.text and '쪽' in t.text:
                new = RANGE_REF.sub(lambda m: m.group(0) if keep(m) else
                                    one(m.group(1)) + m.group(2) + one(m.group(3)) + m.group(4), t.text)
                new = REF.sub(lambda m: m.group(0) if keep(m) else
                              '·'.join(one(x.strip()) for x in m.group(1).split('·')) + m.group(2), new)
                changed += new != t.text
                t.text = new
        for sh in s.shapes:
            if getattr(sh, 'has_table', False) and sh.has_table:
                tb = sh.table
                heads = [tb.cell(0, c).text.strip() for c in range(len(tb.columns))]
                if '쪽' in heads:
                    col = heads.index('쪽')
                    for r in range(1, len(tb.rows)):
                        for t in tb.cell(r, col)._tc.iter(qn('a:t')):
                            if t.text:
                                t.text = re.sub(r'\d+', lambda m: one(m.group()), t.text)
    return changed


def set_sections(prs, sections) -> None:
    """sections: [(name, [slide, ...]), ...] — replaces the PowerPoint section list."""
    root = prs.part._element
    ext_lst = root.find(qn('p:extLst'))
    if ext_lst is None:
        ext_lst = etree.SubElement(root, qn('p:extLst'))
    for ext in ext_lst.findall(qn('p:ext')):
        if ext.get('uri') == SECTION_URI:
            ext_lst.remove(ext)
    ext = etree.Element(f'{{{P}}}ext', uri=SECTION_URI)
    ext_lst.insert(0, ext)
    lst = etree.SubElement(ext, f'{{{P14}}}sectionLst', nsmap={'p14': P14})
    for name, slides in sections:
        sec = etree.SubElement(lst, f'{{{P14}}}section', name=name, id='{%s}' % str(uuid.uuid4()).upper())
        il = etree.SubElement(sec, f'{{{P14}}}sldIdLst')
        for s in slides:
            etree.SubElement(il, f'{{{P14}}}sldId', id=str(s.slide_id))


def sections_of(prs) -> list:
    """[(name, [slide, ...])] from the current file. Names are unescaped ('&#54364;' -> '표') so they go
    straight back into set_sections without double escaping."""
    by_id = {s.slide_id: s for s in prs.slides}
    xml = etree.tostring(prs.part._element).decode()
    out = []
    for name, body in re.findall(r'<p14:section name="([^"]+)"[^>]*><p14:sldIdLst>(.*?)</p14:sldIdLst>', xml):
        out.append((html.unescape(name), [by_id[int(i)] for i in re.findall(r'id="(\d+)"', body) if int(i) in by_id]))
    return out


def clone_shape(slide, shp, name=None):
    """Deep-copy a shape on the same slide with a fresh shape id (a plain deepcopy keeps the old id and
    check_deck reports 'duplicate shape id'). Returns the new shape (last in z-order)."""
    el = deepcopy(shp._element)
    slide.shapes._spTree.append(el)
    ids = [int(e.get('id')) for e in slide.shapes._spTree.iter() if e.tag.endswith('}cNvPr') and e.get('id')]
    el.find('.//' + qn('p:cNvPr')).set('id', str(max(ids) + 1))
    new = slide.shapes[-1]
    if name:
        new.name = name
    return new


# ---------------- layout ----------------

def push_body_below(slide, top_in: float, bottom_in: float = 6.72) -> None:
    """Move figures/tables that start above `top_in` down; scale figures / shrink table rows to fit."""
    for sh in slide.shapes:
        if sh.name not in ('ContentFigure', 'SummaryTable') and not (getattr(sh, 'has_table', False) and sh.has_table):
            continue
        if sh.top >= Inches(top_in):
            continue
        if getattr(sh, 'has_table', False) and sh.has_table:
            sh.top = Inches(top_in)
            rows = sh.table.rows
            if sh.top + sh.height > Inches(bottom_in):
                h = int((Inches(bottom_in) - sh.top) / len(rows))
                for r in rows:
                    r.height = h
                sh.height = h * len(rows)
        else:
            scale = min(1.0, (Inches(bottom_in) - Inches(top_in)) / sh.height)
            cx = sh.left + sh.width / 2
            sh.width, sh.height = int(sh.width * scale), int(sh.height * scale)
            sh.left, sh.top = int(cx - sh.width / 2), Inches(top_in)
