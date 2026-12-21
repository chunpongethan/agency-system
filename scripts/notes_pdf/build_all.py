"""Build A4 PDFs of the training study-notes pages into frontend/public/training/pdf/.
Run: python3 scripts/notes_pdf/build_all.py  (needs playwright + chromium + Noto Sans CJK SC)
"""
import re, sys, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
D=os.path.join(HERE,'..','..','frontend','public','training')+'/'
PAGES={'sales-process-notes':'新人销售流程','property-notes':'私行房产收益方案','par-notes':'香港分红险','ci-medical-notes':'重疾险与高端医疗',
 'family-office-notes':'承瑞家族办公室','hk-identity-notes':'香港身份·升学·税务','crs-notes':'CRS与境外保单税务'}
CSS=open(os.path.join(HERE,'print.css')).read()
def printable(src):
    t=re.sub(r'<script\b[^>]*>.*?</script>','',src,flags=re.S)
    t=re.sub(r'<a class="pdfdl".*?</a>','',t,flags=re.S)
    def link(m):
        return f'<span class="lk">{m.group(2)}<i>{m.group(1).replace("https://app.heritree.hk","")}</i></span>'
    t=re.sub(r'<div class="links">(.*?)</div>',lambda m:'<div class="links"><b>配套学习</b>'+re.sub(r'<a class="\w+" href="([^"]+)">(.*?)</a>',link,m.group(1))+'</div>',t,flags=re.S)
    def path(m):
        inner=re.sub(r'<a href="([^"]+)">(.*?)</a>',lambda a:f'<div class="pp" data-u="{a.group(1).replace("https://app.heritree.hk","") if a.group(1).startswith("http") else ""}">{a.group(2)}</div>',m.group(0),flags=re.S)
        return inner
    t=re.sub(r'<div class="path">.*?</div>\s*(?=<div class="prog">|<p|</section>)',path,t,flags=re.S)
    t=t.replace('<div class="rq"><button type="button">','<div class="rq"><div class="qq">').replace('</button><div class="ans">','</div><div class="ans">')
    nav=re.search(r'<nav class="toc".*?</nav>',t,re.S).group(0)
    items=[(i,l) for i,l in re.findall(r'<a href="#([^"]+)">(.*?)</a>',nav) if i!='start']
    rows=''
    for sid,lab in items:
        m=re.search(rf'id="{sid}".*?<h2>(.*?)</h2>',t,re.S)
        title=re.sub('<[^>]+>','',m.group(1)) if m else ''
        parts=lab.split(' ',1)
        n,name=(parts[0],parts[1]) if parts[0].isdigit() and len(parts)>1 else ('·',lab)
        rows+=f'<li><span class="n">{n}</span><span class="t">{name}</span><span class="d">{title}</span></li>'
    toc=f'<section class="contents"><h2>目录</h2><ol>{rows}</ol><p class="cnote">本 PDF 由 H5 学习笔记整理而成。「配套学习」所列网址均在 app.heritree.hk 下，需输入培训密码。</p></section>'
    t=t.replace(nav,toc)
    t=t.replace('<div class="prog">','<div class="prog" style="display:none">')
    t=re.sub(r'<button class="mark".*?</button>','',t,flags=re.S)
    t=t.replace('<input type="checkbox"','<span class="box"></span><input type="checkbox" style="display:none"')
    t=t.replace('</head>',f'<style>{CSS}</style></head>')
    return t
os.makedirs(D+'pdf',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    for slug,name in PAGES.items():
        t=printable(open(D+slug+'.html',encoding='utf-8').read())
        import tempfile; tmp=os.path.join(tempfile.gettempdir(),f'{slug}.print.html'); open(tmp,'w',encoding='utf-8').write(t)
        pg=b.new_page(); pg.goto('file://'+tmp); pg.wait_for_timeout(700)
        out=D+f'pdf/{slug}.pdf'
        pg.pdf(path=out,format='A4',print_background=True,display_header_footer=True,header_template='<div></div>',
          footer_template=f'<div style="width:100%;font-size:8px;color:#9A7B5A;padding:0 14mm;display:flex;justify-content:space-between;font-family:Noto Sans CJK SC"><span>承瑞商学院 · {name}详细学习笔记 · 内部培训材料，不可外传</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
          margin={'top':'16mm','bottom':'18mm','left':'14mm','right':'14mm'})
        pg.close(); print(slug, os.path.getsize(out))
    b.close()
