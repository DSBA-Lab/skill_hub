"""Bring presenter slides onto the shared design language (in memory, slide by slide), then fonts (zip).

    from normalize import normalize_slide, normalize_fonts
    for s in prs.slides: normalize_slide(s, emphasis=True)
    prs.save(out); normalize_fonts(out)

What it does (layout, wording and figures are never touched):
  colours   navy variants → 163866, black/dark text → 242B35, greys → 5F6B7A
  tables    banded template style, navy header text white ExtraBold, neutral fills/borders removed
            (semantic status fills 충족/부분/미충족 are kept)
  emphasis  highlight / underline → navy bold
  sizes     text >= 9pt, table text >= 10pt
  fonts     everything → NanumSquareOTF_ac family (Helvetica etc. cannot be embedded on Mac)
"""
from __future__ import annotations

import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

from deck_style import BOLD, FONT, INK, MIN_TABLE_PT, MIN_TEXT_PT, NAVY, SUB, TABLE_STYLE, XBOLD

NAVY_VARIANTS = {'193B69', '153866', '203864', '203662'}
TEXT_COLORS = {'000000': INK, '202936': INK, '111111': INK, '404040': INK,
               '595959': SUB, '5C6778': SUB, '8C8C8C': SUB}
NEUTRAL_FILLS = {'FFFFFF', 'F2F2F2', 'FAFAFA', 'F6F8FB', 'CFD5EA', 'E9EBF5', 'E8EDF4', 'F5F7FA'}
BORDERS = ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB', 'a:lnTlToBr', 'a:lnBlToTr')
TEXT_PROPS = {qn('a:rPr'), qn('a:defRPr'), qn('a:endParaRPr')}
BOLD_OF = {FONT: BOLD, 'NanumSquare': BOLD}
FONT_MAP = {'Helvetica': FONT, 'Gill Sans MT': BOLD, 'Gmarket Sans Bold': BOLD, 'NanumSquare': FONT,
            'NanumSquare Bold': BOLD, 'NanumSquare ExtraBold': XBOLD, 'NanumSquareOTF': FONT,
            'NanumSquareOTF ExtraBold': XBOLD}
FONT_EL = re.compile(r'<a:(latin|ea|cs|sym)\s+typeface="([^"]*)"[^>]*?/>')
ATTRS = 'panose="020B0600000101010101" pitchFamily="34" charset="-127"'


def put_fill(rpr, color):
    """a:solidFill must follow a:ln and precede effects/highlight/underline/fonts in a:rPr."""
    for old in rpr.findall(qn('a:solidFill')):
        rpr.remove(old)
    fill = OxmlElement('a:solidFill')
    clr = OxmlElement('a:srgbClr')
    clr.set('val', color)
    fill.append(clr)
    ln = rpr.find(qn('a:ln'))
    (ln.addnext if ln is not None else (lambda e: rpr.insert(0, e)))(fill)


def _in_text(el):
    return any(a.tag in TEXT_PROPS for a in el.iterancestors())


def normalize_slide(slide, emphasis=True) -> dict:
    root, stats = slide._element, dict(colors=0, tables=0, emphasis=0, min_size=0)
    for clr in root.iter(qn('a:srgbClr')):
        v = (clr.get('val') or '').upper()
        new = NAVY if v in NAVY_VARIANTS else (TEXT_COLORS.get(v) if _in_text(clr) else None)
        if new and new != v:
            clr.set('val', new); stats['colors'] += 1
    for tbl in root.iter(qn('a:tbl')):
        pr = tbl.find(qn('a:tblPr'))
        pr.set('firstRow', '1'); pr.set('bandRow', '1')
        sid = pr.find(qn('a:tableStyleId'))
        if sid is None:
            sid = OxmlElement('a:tableStyleId'); pr.append(sid)
        sid.text = TABLE_STYLE
        for r, tr in enumerate(tbl.findall(qn('a:tr'))):
            for tc in tr.findall(qn('a:tc')):
                tcpr = tc.find(qn('a:tcPr'))
                if tcpr is None:
                    continue
                for tag in BORDERS:
                    for ln in tcpr.findall(qn(tag)):
                        tcpr.remove(ln)
                fill = tcpr.find(qn('a:solidFill'))
                fv = (fill[0].get('val') or '').upper() if fill is not None and len(fill) else None
                if r and fv in NEUTRAL_FILLS:
                    tcpr.remove(fill)
                if r and tcpr.find(qn('a:noFill')) is not None:
                    tcpr.remove(tcpr.find(qn('a:noFill')))
                if r == 0 and fv == NAVY:
                    for rpr in tc.iter(qn('a:rPr')):
                        put_fill(rpr, 'FFFFFF'); rpr.set('b', '1')
                        for t in ('a:latin', 'a:ea', 'a:cs'):
                            if rpr.find(qn(t)) is not None:
                                rpr.find(qn(t)).set('typeface', XBOLD)
        stats['tables'] += 1
    if emphasis:
        for rpr in root.iter(qn('a:rPr')):
            hl, ul = rpr.find(qn('a:highlight')), rpr.get('u') not in (None, 'none')
            if hl is None and not ul:
                continue
            if hl is not None:
                rpr.remove(hl)
            if ul:
                del rpr.attrib['u']
            rpr.set('b', '1'); put_fill(rpr, NAVY)
            for t in ('a:latin', 'a:ea', 'a:cs'):
                f = rpr.find(qn(t))
                if f is not None and f.get('typeface') in BOLD_OF:
                    f.set('typeface', BOLD_OF[f.get('typeface')])
            stats['emphasis'] += 1
    for rpr in root.iter(qn('a:rPr')):
        sz = rpr.get('sz')
        if sz:
            floor = (MIN_TABLE_PT if any(a.tag == qn('a:tbl') for a in rpr.iterancestors()) else MIN_TEXT_PT) * 100
            if int(sz) < floor:
                rpr.set('sz', str(floor)); stats['min_size'] += 1
    return stats


def normalize_fonts(path) -> int:
    """Rewrite non-family fonts in every XML part (slides, masters, theme) of a saved .pptx."""
    path, n = Path(path), 0
    with tempfile.NamedTemporaryFile(suffix='.pptx', delete=False) as tmp:
        tmp_path = Path(tmp.name)
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp_path, 'w', zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith('.xml'):
                xml = data.decode('utf-8')

                def sub(m):
                    nonlocal n
                    tag, face = m.groups()
                    if face in FONT_MAP:
                        n += 1
                        return f'<a:{tag} typeface="{FONT_MAP[face]}" {ATTRS}/>'
                    return m.group(0)
                xml = FONT_EL.sub(sub, xml)
                data = xml.encode('utf-8')
            dst.writestr(info, data)
    shutil.move(tmp_path, path)
    return n
