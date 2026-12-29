import sys, math; sys.path.insert(0, "."); import bpy, scene as S, marionnettes as N
s=S.raz(); S.ciel(s,(.02,.03,.06),.5); m=N.feutre("mur",(.12,.13,.16)); N.boite((0,0,-.05),(8,8,.1),N.bois("sol",(.2,.1,.05)),bis=0); N.boite((0,1.3,1),(8,.1,3),m,bis=0)
q=sys.argv[1]
if q=="trio":
    a=N.Garcon(-.62,0,0,-1.35); a.V.regle((.35,.0),1,0,.9,.6,-.4,.0); a.pose(g=(.13,.07,.16),d=(.13,-.07,.16)); b=N.Mamie(.12,.1,0,-1.75); b.V.regle((-.2,-.2),.78,0,.5,.2,.7); N.seau(-.20,-.25,0); N.seau(.52,-.25,0); c=N.Chat(.86,-.05,0,-1.9); S.camera((.05,-3.1,.95),(.05,0,.60),52,2.8)
elif q=="g": a=N.Garcon(0,0,0,-1.45); a.V.regle((.1,.1),1,0,1,.8,-.3,.45,.045); a.pose(g=(.12,.06,.20),d=(.12,-.06,.20)); S.camera((.1,-1.5,.95),(0,0,.80),60,2.0)
else: b=N.Mamie(0,0,0,-1.45); b.V.regle((0,-.15),.72,.25,.6,.1,.9); S.camera((.1,-1.6,1.02),(0,-.1,.93),60,2.0)
S.lampe("AREA",(-2,-2.2,2.6),(0,0,.7),60,(1,.72,.42),.7); S.lampe("AREA",(2.2,.7,2.4),(0,0,.8),70,(.45,.62,1),.6); S.lampe("AREA",(1.5,-3,1.2),(0,0,.6),10,(.6,.7,1),1.5)
S.regler(s,sys.argv[2],int(sys.argv[3]),20); s.render.resolution_y=int(int(sys.argv[3])*float(sys.argv[4])); bpy.ops.render.render(write_still=True)
