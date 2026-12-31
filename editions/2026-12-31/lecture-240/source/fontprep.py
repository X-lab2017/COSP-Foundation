"""Prepare local, embedded CJK subfonts. Use the SC face, not the Japanese default."""
import os,string
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
import fitz
BASE=Path(__file__).resolve().parent
def prepare():
 out=BASE/'.fontcache'
 out.mkdir(exist_ok=True)
 fdir=Path(os.environ.get('COSP_FONTS','/usr/share/fonts/opentype/noto'))
 text=''.join(f.read_text(encoding='utf8') for f in list(BASE.glob('*.py'))+list(BASE.glob('*.json'))+[BASE/'reader.md']+list(BASE.glob('deep/*.json'))+[BASE/'deep/pairs']+list(BASE.glob('deep/*.md')))
 chars=set(text+string.printable+'①②③④⑤⑥⑦⑧◇ ○一二三四五六七八九十■%→—·、（）！？“”。　〔〕｜／−＋≈×…「」［］')
 chars={c for c in chars if ord(c)>=32}
 prior=out/'chars'
 key=''.join(sorted(chars))
 refresh=not prior.exists() or key!=prior.read_text(encoding='utf8')
 faces={}
 for name,kind in [('Song','SerifCJK-Regular'),('Bold','SerifCJK-Bold'),('Hei','SansCJK-Bold'),('Light','SansCJK-Regular')]:
  dst=out/(name+'.otf')
  if refresh or not dst.exists():
   f=TTFont(fdir/('Noto'+kind+'.ttc'),fontNumber=2)
   o=subset.Options();o.layout_features=[];o.retain_gids=True
   ss=subset.Subsetter(options=o);ss.populate(text=key);ss.subset(f);f.save(dst)
  faces[name]=fitz.Font(fontfile=str(dst))
 prior.write_text(key,encoding='utf8')
 return faces
if __name__=='__main__':prepare()
