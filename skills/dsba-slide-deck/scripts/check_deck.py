"""Pre-delivery checks for a deck: things that make PowerPoint repair the file or mislead readers.

    python check_deck.py deck.pptx [--refs] [--fix-ids out.pptx]

  schema     child order / duplicates in rPr, pPr, bodyPr (one autofit), tcPr, tblPr
  ids        duplicate shape ids per slide; duplicate a16 colId/rowId per table (empty-column bug)
  pages      main page labels == slide position; appendix labels A-1..
  fonts      any typeface outside the NanumSquareOTF_ac family; text < 9pt, table text < 10pt
  --refs     every 'N쪽' with the title of the slide it points to (read them!)
Exit code 1 when a blocking problem is found.
"""
import re
import sys
import zipfile
from collections import Counter

from lxml import etree
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.shapes import MSO_SHAPE_TYPE

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
RUN = ['ln', 'noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill', 'grpFill', 'effectLst', 'effectDag',
       'highlight', 'uLnTx', 'uLn', 'uFillTx', 'uFill', 'latin', 'ea', 'cs', 'sym', 'hlinkClick',
       'hlinkMouseOver', 'rtl', 'extLst']
SEQ = {'rPr': RUN, 'defRPr': RUN, 'endParaRPr': RUN,
       'pPr': ['lnSpc', 'spcBef', 'spcAft', 'buClrTx', 'buClr', 'buSzTx', 'buSzPct', 'buSzPts', 'buFontTx',
               'buFont', 'buNone', 'buAutoNum', 'buChar', 'buBlip', 'tabLst', 'defRPr', 'extLst'],
       'bodyPr': ['prstTxWarp', 'noAutofit', 'normAutofit', 'spAutoFit', 'scene3d', 'sp3d', 'flatTx', 'extLst'],
       'tcPr': ['lnL', 'lnR', 'lnT', 'lnB', 'lnTlToBr', 'lnBlToTr', 'cell3D', 'noFill', 'solidFill', 'gradFill',
                'blipFill', 'pattFill', 'grpFill', 'headers', 'extLst'],
       'tblPr': ['noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill', 'grpFill', 'effectLst', 'effectDag',
                 'tableStyle', 'tableStyleId', 'extLst']}
CHOICE = ({'noAutofit', 'normAutofit', 'spAutoFit'}, {'noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill', 'grpFill'},
          {'buNone', 'buAutoNum', 'buChar', 'buBlip'})
FAMILY = ('NanumSquareOTF_ac', '+mn-', '+mj-', 'Wingdings', 'Arial')


def schema_problems(path):
    out = Counter()
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not (name.startswith('ppt/') and name.endswith('.xml')):
                continue
            root = etree.fromstring(z.read(name))
            for tag, order in SEQ.items():
                for el in root.iter(f'{{{A}}}{tag}'):
                    kids = [etree.QName(c).localname for c in el if etree.QName(c).namespace == A]
                    idx = [order.index(k) if k in order else -1 for k in kids]
                    bad = (-1 in idx or idx != sorted(idx) or len(kids) != len(set(kids))
                           or any(sum(k in g for k in kids) > 1 for g in CHOICE))
                    if bad:
                        out[(name.rsplit('/', 1)[-1], tag, tuple(kids))] += 1
            if re.match(r'ppt/slides/slide\d+\.xml$', name):
                ids = Counter(re.findall(rb'<p:cNvPr id="(\d+)"', z.read(name)))
                for k, v in ids.items():
                    if v > 1:
                        out[(name.rsplit('/', 1)[-1], 'duplicate shape id', k.decode())] += 1
    return out


def main(argv):
    path = argv[1]
    prs = Presentation(path)
    blocking = []
    probs = schema_problems(path)
    for (part, tag, info), n in probs.most_common(20):
        blocking.append(f'schema {part}: {tag} {info} x{n}')
    title = lambda s: next((sh.text_frame.text.split('\n')[0][:34] for sh in s.shapes if sh.has_text_frame
                            and Inches(.55) <= sh.top < Inches(1.15)), '')
    a16 = '{http://schemas.microsoft.com/office/drawing/2014/main}'
    faces, small = Counter(), []
    for i, s in enumerate(prs.slides, 1):
        for tbl in s._element.iter(f'{{{A}}}tbl'):
            for tag in ('colId', 'rowId'):
                vals = [e.get('val') for e in tbl.iter(a16 + tag)]
                if len(vals) != len(set(vals)):
                    blocking.append(f'p{i}: duplicate table {tag} (PowerPoint shows an empty column/row) → --fix-ids')
        for rpr in s._element.iter(f'{{{A}}}rPr'):
            sz = rpr.get('sz')
            in_tbl = any(etree.QName(a).localname == 'tbl' for a in rpr.iterancestors())
            if sz and int(sz) < (1000 if in_tbl else 900):
                small.append(i)
            for t in ('latin', 'ea', 'cs'):
                f = rpr.find(f'{{{A}}}{t}')
                if f is not None and f.get('typeface') and not f.get('typeface').startswith(FAMILY):
                    faces[f.get('typeface')] += 1
    labels = []
    for i, s in enumerate(prs.slides, 1):
        box = next((sh for sh in s.shapes if sh.has_text_frame and sh.top > Inches(6.9) and sh.left > Inches(9)), None)
        labels.append(box.text_frame.text.strip() if box is not None else '')
    wrong = [(i, l) for i, l in enumerate(labels, 1) if l.isdigit() and int(l) != i]
    if wrong:
        blocking.append(f'page labels not equal to position: {wrong[:8]}')
    warns = []
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE and sh.name != 'Logo' and (
                    sh.left + sh.width > Inches(12.66) or sh.top + sh.height > Inches(6.78)):
                warns.append(f'p{i} {sh.name}: picture outside body area (x <= 12.64, bottom <= 6.75 in)')
    print(f'{path}: {len(prs.slides)} slides')
    print('  fonts outside family:', dict(faces) or 'none')
    print('  small text on pages:', sorted(set(small)) or 'none')
    for b in blocking:
        print('  BLOCK', b)
    for w in warns:
        print('  WARN', w)
    if '--refs' in argv:
        for i, s in enumerate(prs.slides, 1):
            txt = ' '.join(t.text for t in s._element.iter(f'{{{A}}}t') if t.text)
            for m in re.finditer(r'(\d+(?:\s*[·–-]\s*\d+)*)\s*쪽', txt):
                nums = [int(x) for x in re.findall(r'\d+', m.group(1))]
                print(f'  ref p{i} {m.group(0)} ->', [title(prs.slides[n - 1]) for n in nums if 0 < n <= len(prs.slides)])
    if '--fix-ids' in argv:
        sys.path.insert(0, __file__.rsplit('/', 1)[0])
        from deck_ops import fix_table_ids
        print('  fixed table ids:', fix_table_ids(prs))
        prs.save(argv[argv.index('--fix-ids') + 1])
    return 1 if blocking else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
