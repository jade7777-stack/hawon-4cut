"""frames/ 폴더의 프레임 PNG(사진 칸이 투명)를 읽어 frames.js를 만듭니다.
사용: python3 _tools/build_frames.py   (하원초 졸업네컷 폴더에서 실행)
frames/frames.json 에 순서·이름·메시지 위치를 적습니다."""
import json, base64, os, sys
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, here)
def segs(v, minlen):
    out=[];start=None
    for i,x in enumerate(list(v)+[False]):
        if x and start is None: start=i
        if not x and start is not None:
            if i-start>=minlen: out.append((start,i))
            start=None
    return out
def holes(a):
    m = a[...,3] < 128
    res=[]
    for c0,c1 in segs(m.any(0), 60):
        for r0,r1 in segs(m[:,c0:c1].mean(1)>0.3, 60):
            sub=m[r0:r1,c0:c1]; cols=np.where(sub.mean(0)>0.3)[0]
            res.append(dict(x=int(c0+cols[0]),y=int(r0),w=int(cols[-1]-cols[0]+1),h=int(r1-r0)))
    # 위→아래, 왼→오 (세로 띠는 띠별로)
    return res
meta = json.load(open(os.path.join(root,'frames','frames.json'),encoding='utf-8'))
out=[]
for f in meta:
    p=os.path.join(root,'frames',f['file']); im=Image.open(p).convert('RGBA'); a=np.array(im)
    hs=holes(a)
    order=f.get('order','rows')
    if order=='strips':   # 왼쪽 띠 4칸 먼저, 오른쪽 띠는 같은 사진 반복
        hs.sort(key=lambda s:(s['x']>im.width/2, s['y']))
        n=len(hs)//2; slots=[dict(s, copy=i%n) for i,s in enumerate(hs)]
    else:
        hs.sort(key=lambda s:(round(s['y']/60), s['x'])); slots=[dict(s, copy=i) for i,s in enumerate(hs)]
    import io; buf=io.BytesIO(); im.save(buf,'WEBP',quality=90,method=5)
    src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
    out.append(dict(name=f['name'], w=im.width, h=im.height, outH=f.get('outH',1800), slots=slots, msg=f.get('msg'), src=src))
    print(f['file'], len(slots), 'slots', [ (s['x'],s['y'],s['w'],s['h']) for s in slots])
open(os.path.join(root,'frames.js'),'w',encoding='utf-8').write('// 자동 생성 파일 (_tools/build_frames.py). 직접 고치지 마세요.\nwindow.CUT_FRAMES = '+json.dumps(out,ensure_ascii=False)+';\n')
print('frames.js written')
