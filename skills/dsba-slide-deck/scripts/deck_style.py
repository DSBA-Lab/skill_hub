"""Design tokens and slide builders for DSBA-template research decks (any project / report type).

Template and logo are swappable: new_deck(template=...), frame_slide(..., logo=None to omit) or set
env DSBA_DECK_TEMPLATE / DSBA_DECK_LOGO. Section labels are free text ("02. 실험 결과", "Appendix A. …").

Frame of every content slide (inches, 13.333 x 7.5). Default lead_style='subtitle' (2026-11 report deck):
  SectionLabel (0.27, 0.20)  14pt Bold navy        e.g. "02. 실험 결과"
  Title        (0.70, 0.67)  28pt ExtraBold navy   topic / area of the slide
  Logo         (12.16, 0.08, 0.97 x 0.507)
  Subtitle     (0.70, 1.28, 12.0)  18pt Bold navy, starts with "※ " — the slide's conclusion
  KeyPoints    (0.69, 1.69, 11.97) 17pt ink, • bullets (marL 330000), 2–3 lines; **bold** marks key phrases
  lower area   from y 3.15: area_heading (17pt Bold navy + 1pt navy underline) then figure/table/bullets
  body area    x 0.70–12.64, bottom <= 6.75
  MetricNote   (0.70, 6.83)  9pt grey  sources / definitions (one paragraph per line)
  page number  (9.62, 7.10, 3.0 x 0.4) 10pt grey, right aligned
Legacy lead_style='lead': ❖ Lead (0.70, 1.29) 16pt "라벨 │ 결론", Detail (0.27, 1.60) 16pt, '라벨:' auto-bold.
"""
from __future__ import annotations

import math
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

SKILL = Path(__file__).resolve().parent.parent
import os
TEMPLATE = Path(os.environ.get('DSBA_DECK_TEMPLATE', SKILL / 'assets' / 'template.pptx'))
LOGO = Path(os.environ.get('DSBA_DECK_LOGO', SKILL / 'assets' / 'dsba_logo.png'))

NAVY, INK, SUB, WHITE = '163866', '242B35', '5F6B7A', 'FFFFFF'
STATUS_FILL = {'충족': 'DFECF7', '부분': 'FFF2CC', '미충족': 'FCE4D6'}   # only semantic cell fills allowed
FONT, BOLD, XBOLD = 'NanumSquareOTF_ac', 'NanumSquareOTF_ac Bold', 'NanumSquareOTF_ac ExtraBold'
TABLE_STYLE = '{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}'  # 보통 스타일 2 - 강조 1 (banded)
MIN_TEXT_PT, MIN_TABLE_PT = 9, 10
BODY_LEFT, BODY_RIGHT, BODY_BOTTOM = .70, 12.64, 6.75
DETAIL_TOP, DETAIL_WIDTH_TEXT = 1.60, 12.1
SUBTITLE_MARK = '※ '
KEYPOINTS_TOP, LOWER_TOP = 1.69, 3.15          # subtitle frame: key points, then the lower (detail) area
AREA_LEFT, AREA_RIGHT, AREA_GAP = .78, 12.64, .38
PALE = 'EEF3F8'                                 # current-section band on divider pages only


def new_deck(template=None) -> Presentation:
    """Empty deck carrying the template master/theme/fonts. `template` may be any .pptx — its slides are
    removed, so an existing team deck can serve as the template."""
    prs = Presentation(str(template or TEMPLATE))
    for sid in list(prs.slides._sldIdLst):
        prs.part.drop_rel(sid.rId)
        prs.slides._sldIdLst.remove(sid)
    return prs


def style_run(r, size, color=INK, face=FONT, bold=False):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = RGBColor.from_string(color)
    rpr = r._r.get_or_add_rPr()
    rpr.set('lang', 'ko-KR')
    for tag in ('a:latin', 'a:ea', 'a:cs'):
        el = rpr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rpr.append(el)
        el.set('typeface', face)


def _textbox(slide, x, y, w, h, name=None):
    sh = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        sh.name = name
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(.1)
    tf.margin_top = tf.margin_bottom = Inches(.05)
    body = tf._txBody.find(qn('a:bodyPr'))
    if not any(body.find(qn(t)) is not None for t in ('a:spAutoFit', 'a:normAutofit', 'a:noAutofit')):
        body.insert(0, OxmlElement('a:spAutoFit'))   # never add a second autofit element
    return sh


def _bullet(p, char, font, mar_l, indent, line_pct, level=0):
    ppr = p._p.get_or_add_pPr()
    ppr.set('marL', str(mar_l))
    ppr.set('indent', str(indent))
    if level:
        ppr.set('lvl', str(level))
    ln = etree.SubElement(ppr, qn('a:lnSpc'))
    etree.SubElement(ln, qn('a:spcPct'), val=str(line_pct))
    etree.SubElement(ppr, qn('a:buFont'), typeface=font)
    etree.SubElement(ppr, qn('a:buChar'), char=char)


def text_box(slide, x, y, w, h, lines, size, color=INK, face=FONT, bold=False, align=None, name=None):
    sh = _textbox(slide, x, y, w, h, name)
    tf = sh.text_frame
    for i, line in enumerate([lines] if isinstance(lines, str) else lines):
        p = tf.paragraphs[0] if not i else tf.add_paragraph()
        if align is not None:
            p.alignment = align
        r = p.add_run()
        r.text = line
        style_run(r, size, color, face, bold)
    return sh


def _labeled_runs(p, text, size, color, label_bold=True):
    """'라벨: 내용' / '라벨 │ 내용' → bold label run + regular rest."""
    for sep in (' │ ', ': '):
        if sep in text and len(text.split(sep, 1)[0]) <= 14:
            label, rest = text.split(sep, 1)
            r = p.add_run(); r.text = label; style_run(r, size, color, BOLD, label_bold)
            r = p.add_run(); r.text = sep + rest; style_run(r, size, color, FONT, False)
            return
    r = p.add_run(); r.text = text; style_run(r, size, color, FONT, False)


def _rich_runs(p, text, size, color):
    """'**굵게** 나머지' → bold runs for the marked spans, regular runs elsewhere (no automatic label)."""
    parts = text.split('**')
    for k, part in enumerate(parts):
        if part:
            r = p.add_run(); r.text = part
            style_run(r, size, color, BOLD if k % 2 else FONT, bool(k % 2))


def bullets(slide, lines, size=16, y=DETAIL_TOP, name='Detail', x=.27, w=13.20, hang=920759,
            rich=False, space_after=None):
    """Detail bullets. A line starting with '- ' becomes a sub-item ('–', deeper indent, 1pt smaller).
    x, w: box position (use a narrow column beside a figure). hang: text indent in EMU (920759 = full
    detail width; 330000 = subtitle frame / area column). rich=True: '**굵게**' spans instead of the
    legacy automatic bold '라벨:' prefix. space_after: points after each paragraph."""
    sh = _textbox(slide, x, y, w, .60, name)
    tf = sh.text_frame
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if not i else tf.add_paragraph()
        sub = line.startswith('- ')
        body, pt = (line[2:] if sub else line), size - (1 if sub else 0)
        if rich:
            _rich_runs(p, body, pt, INK)
        else:
            _labeled_runs(p, body, pt, INK)
        _bullet(p, '–' if sub else '•', 'Arial', hang + (400000 if sub else 0), -285750, 130000, level=2)
        if space_after:
            p.space_after = Pt(space_after)
    return sh


def text_height(lines, size=16, width=DETAIL_WIDTH_TEXT) -> float:
    """Rough rendered height (in) of wrapped lines: CJK 1em, Latin 0.6em, space 0.3em, 1.2 em x 1.3 spacing."""
    n = 0
    for line in lines:
        em = sum(1.0 if ord(c) > 0x1100 else (0.3 if c == ' ' else 0.6) for c in line)
        n += max(1, math.ceil(em * size / 72 / width))
    return n * size * 1.2 * 1.3 / 72 + .1


def frame_slide(prs, *, section, title, lead, detail=(), note='', notes='', page=None, logo=LOGO,
                lead_style='subtitle'):
    """Blank-layout content slide with the standard frame. Returns (slide, body_top_in).
    lead_style='subtitle' (default): '※ ' subtitle 18pt + KeyPoints 17pt ('**굵게**' allowed); body_top is
    LOWER_TOP (3.15) when key points exist — put area_heading(...) there. note may hold several lines
    (list or '\n'): definitions first, sources second. lead_style='lead': legacy ❖ lead + 16pt detail."""
    blank = next((l for l in prs.slide_layouts if l.name in ('빈 화면', 'Blank')), prs.slide_layouts[6])
    s = prs.slides.add_slide(blank)
    text_box(s, .27, .20, 7.51, .33, section, 14, NAVY, BOLD, True, name='SectionLabel')
    text_box(s, .70, .67, 10.95, .49, title, 28, NAVY, XBOLD, True, name='Title')
    if logo:
        s.shapes.add_picture(str(logo), Inches(12.16), Inches(.08), Inches(.97), Inches(.507)).name = 'Logo'
    if lead_style == 'subtitle':
        text = lead if lead.startswith(SUBTITLE_MARK.strip()) else SUBTITLE_MARK + lead
        text_box(s, .70, 1.28, 12.0, .39, text, 18, NAVY, BOLD, True, name='Subtitle')
        body_top = 1.85
        if detail:
            bullets(s, list(detail), size=17, y=KEYPOINTS_TOP, name='KeyPoints', x=.69, w=11.97,
                    hang=330000, rich=True)
            body_top = max(LOWER_TOP, KEYPOINTS_TOP + text_height(detail, 17, 11.6) + .12)
    else:
        lead_box = _textbox(s, .70, 1.29, 11.94, .27, 'Lead')
        p = lead_box.text_frame.paragraphs[0]
        r = p.add_run(); r.text = lead; style_run(r, 16, NAVY, BOLD, True)
        _bullet(p, 'v', 'Wingdings', 285750, -285750, 92000)
        body_top = 1.70
        if detail:
            bullets(s, list(detail))
            body_top = DETAIL_TOP + text_height(detail) + .12
    if note:
        lines = note.split('\n') if isinstance(note, str) else list(note)
        text_box(s, .70, 6.83, 11.95, .30, lines, 9, SUB, FONT, name='MetricNote')
    if page is not None:
        text_box(s, 9.62, 7.10, 3.00, .40, str(page), 10, SUB, FONT, align=PP_ALIGN.RIGHT, name='PageNumber')
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s, body_top


# ---------------- lower area (below the key points) ----------------

def area_heading(slide, text, x=AREA_LEFT, y=LOWER_TOP, w=AREA_RIGHT - AREA_LEFT, name='AreaHeading'):
    """Heading of a lower-area block: 17pt Bold navy + 1pt navy underline at y+0.42. Returns content top (in).
    Over a figure the heading names the figure; a figure's explanation column gets no heading of its own."""
    box = text_box(slide, x, y, w, .36, text, 17, NAVY, BOLD, True, name=name)
    tf = box.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    line = slide.shapes.add_connector(1, Inches(x), Inches(y + .42), Inches(x + w), Inches(y + .42))
    line.line.color.rgb = RGBColor.from_string(NAVY)
    line.line.width = Pt(1)
    line.name = name + 'Line'
    return y + .55


def area_bullets(slide, lines, x, y, w, *, size=14, name='AreaNotes'):
    """Bullets inside the lower area (figure explanation or one column): 14pt, '**굵게**' key phrases,
    4pt after each line. Write sentences with a bold key phrase, not '라벨: 내용'."""
    return bullets(slide, list(lines), size=size, y=y, name=name, x=x, w=w, hang=330000, rich=True,
                   space_after=4)


def figure_area(slide, png, heading, lines, *, top=LOWER_TOP, fig_w=5.6, gap=AREA_GAP, size=14):
    """Figure with its heading on the left, explanation bullets on the right with no heading.
    Bullets follow the order the figure is read. Returns (picture, notes_box)."""
    content = area_heading(slide, heading, AREA_LEFT, top, fig_w)
    pic = _place(slide, png, AREA_LEFT, content, fig_w, BODY_BOTTOM - content, 'AreaFigure')
    x = AREA_LEFT + fig_w + gap
    box = area_bullets(slide, lines, x, top + .40, AREA_RIGHT - x, size=size, name='FigureNotes')
    return pic, box


def two_columns(slide, left, right, *, top=LOWER_TOP, gap=AREA_GAP, size=14):
    """Two text columns, each (heading, lines): heading + underline, then bullets. Use when the two
    columns compare something (10월 vs 11월, 인수 전 확인 vs 결정할 항목)."""
    w = (AREA_RIGHT - AREA_LEFT - gap) / 2
    boxes = []
    for k, (heading, lines) in enumerate((left, right)):
        x = AREA_LEFT + k * (w + gap)
        content = area_heading(slide, heading, x, top, w, name=('LeftHeading', 'RightHeading')[k])
        boxes.append(area_bullets(slide, lines, x, content - .05, w, size=size,
                                  name=('LeftNotes', 'RightNotes')[k]))
    return boxes


def section_divider(prs, sections, current, *, page=None, label=None, logo=LOGO):
    """Divider page = table of contents with the current section highlighted (pale band + navy bar).
    sections: [(number, name, pages), ...] e.g. ('03', 'TAD 방법론 개발', '21–25쪽'); current: its number."""
    blank = next((l for l in prs.slide_layouts if l.name in ('빈 화면', 'Blank')), prs.slide_layouts[6])
    s = prs.slides.add_slide(blank)
    if logo:
        s.shapes.add_picture(str(logo), Inches(12.16), Inches(.08), Inches(.97), Inches(.507)).name = 'Logo'
    text_box(s, .70, 1.00, 8.0, .28, label or f'Section {current}', 14, SUB, FONT, name='SectionTag')
    text_box(s, .70, 1.30, 8.0, .70, '목차', 36, NAVY, BOLD, True, name='SectionTitle')
    for k, (num, name, pages) in enumerate(sections):
        y = 2.35 + .82 * k
        on = num == current
        if on:
            band = s.shapes.add_shape(1, Inches(.70), Inches(y), Inches(9.8), Inches(.82))
            bar = s.shapes.add_shape(1, Inches(.70), Inches(y), Inches(.05), Inches(.82))
            for shp, col in ((band, PALE), (bar, NAVY)):
                shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor.from_string(col)
                shp.line.fill.background(); shp.shadow.inherit = False
        for x, w, txt, pt, col, face, b, al in (
                (.90, .8, num, 20, NAVY if on else SUB, BOLD if on else FONT, on, None),
                (1.75, 6.4, name, 20, NAVY if on else INK, BOLD, True, None),
                (8.30, 2.0, pages, 14, NAVY if on else SUB, FONT, False, PP_ALIGN.RIGHT)):
            box = text_box(s, x, y, w, .82, txt, pt, col, face, b, align=al)
            box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            box.text_frame._txBody.find(qn('a:bodyPr')).set('anchor', 'ctr')
    if page is not None:
        text_box(s, 9.62, 7.10, 3.00, .40, str(page), 10, SUB, FONT, align=PP_ALIGN.RIGHT, name='PageNumber')
    return s


def table(slide, x, y, col_widths, header, rows, *, row_h=None, bottom=BODY_BOTTOM - .03,
          size=13, strong_cols=(0,), status_col=None, name='SummaryTable'):
    """Template table: navy header (white ExtraBold), banded body, first column bold navy.
    Rows share the space down to `bottom` unless row_h is given. status_col cells get STATUS_FILL.
    Font: use the largest size (<=14pt) at which no cell wraps awkwardly; adjust column widths before
    shrinking text, then render to check."""
    n = len(rows) + 1
    header_h = .42
    body_h = row_h or min(.62, max(.34, (bottom - y - header_h) / max(1, len(rows))))  # compact rows
    frame = slide.shapes.add_table(n, len(col_widths), Inches(x), Inches(y),
                                   Inches(sum(col_widths)), Inches(header_h + body_h * len(rows)))
    frame.name = name
    frame._element.graphic.graphicData.tbl.tblPr.find(qn('a:tableStyleId')).text = TABLE_STYLE
    tbl = frame.table
    tbl.first_row, tbl.horz_banding = True, True
    for c, w in enumerate(col_widths):
        tbl.columns[c].width = Inches(w)
    tbl.rows[0].height = Inches(header_h)
    for r in range(1, n):
        tbl.rows[r].height = Inches(body_h)
    for c, text in enumerate(header):
        cell = tbl.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string(NAVY)
        _cell_text(cell, text, size, WHITE, XBOLD, True)
    for r, row in enumerate(rows, 1):
        for c, text in enumerate(row):
            strong = c in strong_cols
            cell = tbl.cell(r, c)
            if status_col == c:
                key = next((k for k in STATUS_FILL if text.startswith(k)), None)
                if key:
                    cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string(STATUS_FILL[key])
            _cell_text(cell, text, size, NAVY if strong else INK, BOLD if strong else FONT, strong)
    return frame


def _cell_text(cell, text, size, color, face, bold):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Inches(.12)
    cell.margin_top = cell.margin_bottom = Inches(.03)
    tf = cell.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split('\n')):
        p = tf.paragraphs[0] if not i else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = line
        style_run(r, max(size, MIN_TABLE_PT), color, face, bold)


def figure(slide, path, top, *, bottom=BODY_BOTTOM, max_w=BODY_RIGHT - BODY_LEFT, name='ContentFigure'):
    """Insert an image centred in the body area, scaled to fit between `top` and `bottom`."""
    from PIL import Image
    w_px, h_px = Image.open(path).size
    h = bottom - top
    w = h * w_px / h_px
    if w > max_w:
        w, h = max_w, max_w * h_px / w_px
    left = BODY_LEFT + (max_w - w) / 2
    pic = slide.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(w), Inches(h))
    pic.name = name
    return pic


def figure_box(layout, top, *, bottom=BODY_BOTTOM, gap=.35, fig_w=7.9):
    """Size (w, h) in inches of the box a figure fills for a layout: 'full' (one figure), 'side' (figure
    beside bullets, fig_w wide), 'pair' (half of the body each). Draw the figure at this size so its
    fonts keep their size on the slide: slide_figure(*figure_box('pair', top))."""
    h = bottom - top
    if layout == 'full':
        return BODY_RIGHT - BODY_LEFT, h
    if layout == 'side':
        return fig_w, h
    if layout == 'pair':
        return (BODY_RIGHT - BODY_LEFT - gap) / 2, h
    raise ValueError(f'unknown layout {layout!r}: use full, side or pair')


def _place(slide, path, x, top, box_w, box_h, name):
    """Picture scaled to fit box_w x box_h (aspect kept), top-aligned, centred horizontally in the box."""
    from PIL import Image
    w_px, h_px = Image.open(path).size
    w, h = box_w, box_w * h_px / w_px
    if h > box_h:
        w, h = box_h * w_px / h_px, box_h
    pic = slide.shapes.add_picture(str(path), Inches(x + (box_w - w) / 2), Inches(top), Inches(w), Inches(h))
    pic.name = name
    return pic


def figure_pair(slide, left, right, top, *, gap=.35, bottom=BODY_BOTTOM, names=('FigureLeft', 'FigureRight')):
    """Two figures side by side in equal halves of the body width. Use only when both show one thing two ways."""
    box_w = (BODY_RIGHT - BODY_LEFT - gap) / 2
    return [_place(slide, path, BODY_LEFT + k * (box_w + gap), top, box_w, bottom - top, names[k])
            for k, path in enumerate((left, right))]


def figure_side(slide, path, top, lines, *, fig_w=7.9, gap=.35, size=16, bottom=BODY_BOTTOM):
    """Figure on the left (up to fig_w wide) and detail bullets in the right column.
    Keep the bullets in the order the figure is read. Returns (picture, text_box)."""
    pic = _place(slide, path, BODY_LEFT, top, fig_w, bottom - top, 'FigureMain')
    x = BODY_LEFT + fig_w + gap
    box = bullets(slide, lines, size=size, y=top, name='FigureNotes', x=x - .1, w=BODY_RIGHT - x + .1, hang=285750)
    return pic, box


def figure_slide(prs, *, png, section, title, lead, detail=(), note='', notes='', page=None, bottom=BODY_BOTTOM):
    """Content slide whose body is one figure, under the standard frame. detail: at most two bullets."""
    s, top = frame_slide(prs, section=section, title=title, lead=lead, detail=detail, note=note,
                         notes=notes, page=page)
    figure(s, png, top, bottom=bottom)
    return s
