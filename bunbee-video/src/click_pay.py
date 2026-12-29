"""Bee holding the Click & Pay phone with a thumbs-up, transparent: python3 src/click_pay.py OUT.png SCREEN.png size samples"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *
out,scr,k,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
sc,co,L=setup(k,round(k*1.1),spp); c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=3; c.adaptive_threshold=.02
bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(*lin('#d9a5b8'),1); bg.inputs[1].default_value=.75
Bee().pose(dict(scale=.88,loc=(-.16,0,.12),wing=.25,leg=1.0,ant=(-.32,-.30),abdz=.04,screen=scr,hs=1.12,hsL=1.10,gripy=-.36,brow=(.55,0),
  handL=({'grip':1},'grip'),handR=({'fist':1},hand_frame(*UP)),gaze=(0,0),head=(-.02,.06,.03),mouth=(.27,1,.8),squint=.3,
  phone=T(1.08,-1.18,-.26)@R(math.pi/2-.05,0,-.14)@S(1.32)))
aim(co,(0,-14,.62),(0,0,.62),92)
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
