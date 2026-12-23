import sys,glob
from PIL import Image
fs=sys.argv[2:]; W=int(1960/((len(fs)+1)//2)) if len(fs)>4 else 450; H=W*16//9
c=Image.new('RGB',(W*((len(fs)+1)//2 if len(fs)>4 else len(fs)),H*(2 if len(fs)>4 else 1)),(60,40,85)); n=c.width//W
for i,f in enumerate(fs):
    a=Image.open(f).resize((W,H)).convert('RGBA'); c.paste(a,(i%n*W,i//n*H),a)
c.save(sys.argv[1])
