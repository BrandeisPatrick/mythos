"""The white backdrops of the screens, from the set of the game's own lobby (blender/lobby.py), which stays as it is:
blender -b --factory-startup -P tools/white.py -- cover|court|plain|signs out.png width [samples]
cover: the ring stands at two thirds of the width, room for the menu on the left. court: the ring in the middle, for two decks face to face. plain: the folded sheets alone.
signs: the nine signs of the home menu, three by three, on nothing.
The lens is the same for the first three: 2.4 wide to 1 high."""
import os,re,sys
kind,out,wide,n=(sys.argv[sys.argv.index('--')+1:]+['16'])[:4]; out=os.path.abspath(out); src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../blender/lobby.py'); s=open(src).read()
def put(a,b):
    global s
    if a not in s: raise SystemExit('lobby.py has changed: '+a)
    s=s.replace(a,b)
put('destination = Path.cwd() / "build" / "Lobby"','destination = Path(r"%s")'%os.path.join(os.environ.get('TMPDIR','/tmp'),'white')); put('scene.render.threads = 2','scene.render.threads = 3'); put('scene.render.film_transparent = True','scene.render.film_transparent = %s'%(kind=='signs')); put('scene.render.resolution_x = scene.render.resolution_y = 960','scene.render.resolution_x = scene.render.resolution_y = %d'%int(wide))
s=re.sub(r'bpy\.ops\.wm\.save_as_mainfile\(.*\)\n','',s); put('scene.render.filepath = str(destination / (name + ".png"))','scene.render.filepath = r"%s"'%out); put('scene.render.resolution_x = 2880','scene.render.resolution_x = %d'%int(wide)); put('scene.render.resolution_y = 1200','scene.render.resolution_y = %d'%round(int(wide)/2.4))
if kind in ('court','plain'): put('place("Composition", lens, (-4.8,0,34))','place("Composition", lens, (0,0,34))'); put('block(-5,0,32,15,','block(0,0,44,15,')
if kind=='cover': # without the loose triangles
    a=s.index('    for i in range(10):\n        x,y = radial(rng(4.72'); b=s.index('def insignia():'); s=s[:a]+'\n'+s[b:]
if kind=='court': # calm: no orbits, no confetti
    a=s.index('    group("Paper orbits")'); b=s.index('def insignia():'); s=s[:a]+'\n'+s[b:]
if kind=='signs': # two strips at one height flicker; and where the gallery was, the download stands
    put('strip(spin(t,a,.96),0,0,.28,1.57,.12,honey)','strip(spin(t,a,.96),0,0,.28,1.57,.12+(a>0)*.02,honey)')
    a=s.index('    t=tile(4,"Painting")'); b=s.index('    t=tile(5,"Collection")')
    s=s[:a]+'''    t=tile(4,"Download")
    strip(t,0,.30,3.1,2.16,0,navy,.05); strip(t,0,.30,2.66,1.72,.08,cream); strip(t,0,.30,2.40,1.46,.14,indigo); strip(t,0,-1.02,.62,.5,0,navy); strip(t,0,-1.34,1.7,.24,.06,navy,.03)
    piece(t,[(-.26,1.72),(.26,1.72),(.26,.42),(.74,.42),(0,-.42),(-.74,.42),(-.26,.42)],.30,honey)
'''+s[b:]
if kind=='plain':
    a=s.index('    group("Crescent aperture")'); b=s.index('def insignia():'); s=s[:a]+'\n'+s[b:]
sys.argv=['blender','--','Insignia' if kind=='signs' else 'Pearl','100',n]; exec(compile(s,src,'exec'),{'__name__':'__main__','__file__':src})
