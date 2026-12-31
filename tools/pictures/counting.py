"""Charts of the article about the counter (articles/counting.*.html).

python counting.py <28|29|30|bricks> 1 48   renders one picture
python counting.py export                   saves all of them to site/story
One container is 5 openings: teal = opened again, orange = first time on a device. One brick is one attempt to connect a train."""
import sys
if sys.argv[1] == 'export':
    import pathlib
    import numpy as np
    from PIL import Image
    here = pathlib.Path(__file__).resolve().parent
    for n in ('28', '29', '30', 'bricks'):
        im = Image.open(here / f'k-{n}.png').convert('RGBA'); im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32); dark = a[..., :3].max(2) < 12  # only the shadow, its faint end would show the edge of the picture
        a[..., 3] = np.where(dark & (a[..., 3] < 250), np.clip(a[..., 3] - 60, 0, 255), a[..., 3])
        Image.fromarray(a.astype(np.uint8)).save(here.parents[1] / f'site/story/count-{n}.webp', quality=86, method=6)
    sys.exit()
from boxart import *
DAYS={'28':(5,7),'29':(9,6),'30':(13,4)}  # containers: again, first
w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; B=w.node_tree.nodes['Background'].inputs; B[0].default_value=(1,1,1,1)
at=lambda x,y=0,z=0,a=0:Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z')
if name in DAYS:
    again,first=DAYS[name]; load=[TEAL_]*again+[ORG_]*first; cars=-(-len(load)//4); D=22.6
    for n in range(cars):
        m=at(-61+n*D); under(Group(m),20)
        for k,c in enumerate(load[n*4:n*4+4]): closed(Group(m@at((-4.6,4.6)[k%2],0,4.2+5.6*(k//2))),c,9)
    cargo(Group(at(-61+cars*D+5.2)))
    B[1].default_value=.55; light('AREA',(-30,-70,70),(0,0,4),60000,'#ffffff',60); light('AREA',(60,-60,20),(0,0,4),16000,'#ffffff',40)
    camera((1.6,-120,14.2),(1.6,0,7.8),50,ortho=149); render(out,2000,240,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
if name=='bricks':
    q=random.Random(4); x=0; S=2.06; H=5
    for n,c in ((49,MBL),(8,REDD),(5,WHT)):
        cols=-(-n//H); Group(at(x+(cols-1)*S/2,0,-.4)).box(0,0,0,cols*2+2,4,.4,'#6f767c',True)
        for i in range(n): Group(at(x+(i//H)*S,q.uniform(-.04,.04),(i%H)*1.2,q.uniform(-1.6,1.6))).box(0,0,0,2,2,1.2,c,True)
        x+=cols*S+2.4
    mid=(x-2.4-S)/2
    B[1].default_value=.6; light('AREA',(mid-16,-26,26),(mid,0,2),5200,'#fff6ea',12); light('AREA',(mid+24,-16,9),(mid,0,2),1500,'#dbe8ff',12)
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.42)); bpy.context.object.is_shadow_catcher=True
    camera((mid-9,-62,19),(mid+.1,0,2.2),66.5); render(out,2000,560,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
