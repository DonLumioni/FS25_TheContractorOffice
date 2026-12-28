"""Checks the radio in the stand-in game of test_radio_game.py."""
import sys; from test_radio_game import game; MOD = sys.argv[1]
L, g = game(MOD); g.go(30); assert len(g.ev) == 0; g.go(1); assert g.ev.R.text == "Turn the radio on" and not g.ev.N.shown; g.press("R"); assert g.playing and g.ev.R.text == "Turn the radio off" and g.ev.N.shown and g.ev.N.active and abs(g.vol - .5) < 1e-9
g.press("N"); g.press("N"); g.press("B"); assert g.channel == 2; g.go(9); assert g.playing and 0 < g.vol < .2 and len(g.ev) == 0; g.go(25); assert not g.playing; g.go(4); assert g.playing
L.execute("car={supportsRadio=true} tick()"); assert g.playing and g.vol == .5; L.execute("car=nil playing=false tick()"); assert g.playing                      # the game stops its radio on getting out
L.execute("set.a=false car={supportsRadio=true} tick()"); assert not g.playing; L.execute("car=nil tick()"); assert g.playing
g.go(-39); assert not g.playing; g.press("R"); assert g.playing; g.go(1); assert not g.playing and g.ev.R.text == "Turn the radio on"; g.press("R"); L.execute("T.onDelete(r1) tick()"); assert not g.playing and g.vol == .5 and len(g.ev) == 0
L, g = game(MOD, only=False, active=False); g.go(1); g.press("R"); assert g.playing and g.set.a; g.go(25); assert g.playing and g.vol == .5; g.go(1); g.press("R"); assert not g.playing and not g.set.a
L, g = game(MOD); L.execute("g_soundPlayer=nil InfoDialog={show=function(t) said=t end}"); g.go(1); g.press("R"); assert g.said
L, g = game(MOD); L.execute("""parent={} mark={5,1,0,parent=parent} cam={5,2,8} g_cameraManager={getActiveCamera=function() return cam end} getParent=function(n) return n.parent end worldDirectionToLocal=function(n,x,y,z) return x,y,z end setRotation=function(n,x,y,z) n.r=y end
r1.spec_triggerMarkers={triggerMarkers={{node=mark,i3dFilename="m"}}} tick()"""); assert g.mark.r == 0; L.execute("cam[1],cam[3]=13,0 tick()"); assert abs(g.mark.r - 1.5707963) < 1e-6; L.execute("cam[1]=90 cam[3]=90 tick()"); assert abs(g.mark.r - 1.5707963) < 1e-6      # it faces the player, and rests when far away
x = open(sys.argv[1] + "/xml/radioBase.xml").read(); assert 'filename="i3d/markerMusic.i3d"' in x and x.count('id="itemRoot"') == 1
print("radio ok")
