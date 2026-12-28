"""Run with Python 3. Build only the recipient page. Serve dist, never the source directory."""
import json,base64,sys
from pathlib import Path
root=Path(__file__).resolve().parent
page=(root/'index.html').read_text(encoding='utf8')
def read(key):return json.JSONDecoder().raw_decode(page.split('const '+key+'=',1)[1])[0]
template=read('engine')
photos=root/'photos'
files=sorted(p for p in photos.glob('*') if p.suffix.lower() in ['.png','.jpg','.jpeg','.webp'] and not p.name.startswith('.'))
def image(p):
 data=p.read_bytes()
 if data.startswith(b'\x89PNG\r\n\x1a\n'):fmt='png'
 elif data.startswith(b'\xff\xd8\xff'):fmt='jpeg'
 elif data.startswith(b'RIFF') and data[8:12]==b'WEBP':fmt='webp'
 else:raise ValueError(p.name+' 格式错误')
 return 'data:image/'+fmt+';base64,'+base64.b64encode(data).decode()
if not files and '--demo' not in sys.argv:sys.exit('请先放入 2 到 8 张照片；首次看示例请使用 --demo。')
if files and not 2<=len(files)<=8:sys.exit('请放入 2 到 8 张照片，按 01、02 等编号。')
pics=list(map(image,files)) if files else read('examples')
cfg=json.loads((root/'祝福.js').read_text(encoding='utf8').split('window.cardCopy =',1)[1].strip().rstrip(';'))
if not all(isinstance(cfg.get(k),str) for k in ['to','from','first','second','letter','date']):sys.exit('请检查祝福.js')
cfg['pictures']=pics
cfg['captions']=[cfg['first'],cfg['second']]+['我们的 2026']*(len(pics)-2)
if '--with-audio' in sys.argv:
 for token,name in [('__LOCAL_MIX__','mix.m4a')]:
  source=root/'local-audio'/name
  if not source.is_file():sys.exit('未找到 local-audio/mix.m4a')
  data=source.read_bytes()
  if data[4:8]!=b'ftyp':sys.exit('音频请使用 AAC 编码的 M4A')
  template=template.replace(token,'data:audio/mp4;base64,'+base64.b64encode(data).decode())
html=template.replace('__GIFT__',json.dumps(cfg,ensure_ascii=False).replace('<','\\u003c'))
ui='''<style>.guide{display:none}@media(min-width:940px) and (orientation:landscape){.guide{display:block;position:fixed;top:26px;color:#fce5b7;font:16px/1.7 sans-serif;border:1px solid #ffffff26;border-radius:15px;padding:15px 20px;background:#10203caa}.guide small{display:block;font-size:13px;color:#cedbed}.guide.l{left:24px}.guide.r{right:24px}body:has(main.hide #intro[hidden]) .guide{display:none}}</style><aside class="guide l">2027 跨年贺卡<small>相簿 · COUNT 张照片</small></aside><aside class="guide r">轻触点亮烟花<small>左右滑动翻相簿<br>点「读信」看祝福<br>片尾轻点夜空放烟花</small></aside>'''
html=html.replace('</main>','</main>'+ui.replace('COUNT',str(len(pics))),1)
out=root/'dist';out.mkdir(exist_ok=True)
temp=root/'card.tmp';temp.write_text(html,encoding='utf8');temp.replace(out/'index.html')
print('已生成 dist/index.html',len(pics),'张照片')
