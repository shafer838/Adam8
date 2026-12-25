# Picture preparation used for new stories. Usage: python3 prepare.py original.jpg story-id  -> img/<id>.jpg plus the w, h2 and deep values
import sys,os
from PIL import Image,ImageChops
Image.MAX_IMAGE_PIXELS=None
im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((2600,2600))
bb=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((3,3)))).convert('L').point(lambda v:255 if v>38 else 0).getbbox()
if bb and bb[2]-bb[0]>im.width*.6 and bb[3]-bb[1]>im.height*.6: im=im.crop(bb)
W,H=im.size;im=im.crop((int(W*.025),int(H*.025),int(W*.975),int(H*.975)))
r=min(1,1300/im.height if im.height<im.width else 1500/im.width);im=im.resize((int(im.width*r),int(im.height*r)))
os.makedirs('img',exist_ok=True);im.save(f'img/{sys.argv[2]}.jpg',quality=80,progressive=True,optimize=True)
a=im.resize((1,1)).getpixel((0,0));m=max(a) or 1
print(dict(w=im.width,h2=im.height,deep='#%02x%02x%02x'%tuple(int(14+34*(c/m)**2.2) for c in a)))
