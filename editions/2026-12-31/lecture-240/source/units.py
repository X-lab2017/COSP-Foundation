import re,json,fitz
from pathlib import Path
def split(s):
 q=re.split(r'<a id="p([^"]+)"></a>',s)
 return {k if not k.isdigit() else int(k):[i.strip() for i in v.strip().splitlines() if i.strip()] for k,v in zip(q[1::2],q[2::2])}
import os
u=split(Path('reader.md').read_text(encoding='utf-8'))
b=fitz.open(os.environ['COSP_BASE_PDF'])
