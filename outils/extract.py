import sys, json, subprocess, os, io
from lxml import etree
from PIL import Image
src, outdir, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
os.makedirs(outdir, exist_ok=True)
tree = etree.parse(src); root = tree.getroot()
ns = '{http://www.w3.org/2000/svg}'
vb = [float(v) for v in root.get('viewBox').split()]
W, H = vb[2], vb[3]
tops = [g for g in root if g.tag == ns+'g' and g.get('id')]
meta = {'w': W, 'h': H, 'scale': scale, 'items': {}}
for g in tops:
    gid = g.get('id')
    keep = etree.Element(root.tag, nsmap=root.nsmap); keep.attrib.update(root.attrib)
    keep.set('width', str(int(W*scale))); keep.set('height', str(int(H*scale)))
    for c in root:
        if c.tag != ns+'g' or c is g: 
            if c.tag == ns+'g' and c is not g: continue
            keep.append(etree.fromstring(etree.tostring(c)))
    data = etree.tostring(keep)
    png = subprocess.run(['rsvg-convert', '-f', 'png'], input=data, capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    if not bb: print('empty', gid); continue
    pad = 4
    bb = (max(0,bb[0]-pad), max(0,bb[1]-pad), min(im.width,bb[2]+pad), min(im.height,bb[3]+pad))
    crop = im.crop(bb)
    crop.save(os.path.join(outdir, gid + '.png'), optimize=False)
    meta['items'][gid] = {'x': bb[0]/scale, 'y': bb[1]/scale, 'w': (bb[2]-bb[0])/scale, 'h': (bb[3]-bb[1])/scale, 'pw': crop.width, 'ph': crop.height}
    print(gid, meta['items'][gid])
json.dump(meta, open(os.path.join(outdir, 'meta.json'), 'w'), indent=1)
