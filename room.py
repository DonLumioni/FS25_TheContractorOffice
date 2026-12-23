# Example layout picture drawn from the real models.
import build as b
from PIL import Image
I = {k:p for k,_,_,p in b.ITEMS}
def put(k,x,z,turn=0): return b.move(I[k],x,0,z,turn)
W,D = 12.0, 9.0
scene = [b.B("cream",0,-.06,0,W+.3,.05,D+.3,0)]
# back and left walls
for x in (-5,-3,-1,1,3,5): scene += put("wallWindow" if x in (-3,3) else "wallSolid",x,-4.5)
for z in (-3.5,-1.5,.5,2.5): scene += put("wallSolid",-6,z,1)
scene += put("wallShort",-6,4,1)
# meeting area
scene += put("tableRoundMap",-.3,1.0)+put("whiteboard",-.3,-1.6)+put("wallMap",-5.95,.9,1)+put("jobBoard",-5.93,-1.1,1)+put("weatherScreen",-5.94,2.6,1)
for x,z,t in ((-.3,3.05,2),(-2.35,1.0,1),(1.75,1.0,3),(-1.8,2.5,1),(1.2,2.5,3)): scene += put("meetingChair",x,z,t)
# office
scene += put("officeDeskComputer",-4.7,-3.3)+put("officeDeskComputer",-2.7,-3.3)+put("officeChair",-4.75,-2.6,2)+put("officeChair",-2.75,-2.6,2)
scene += put("filingCabinet",-5.6,-2.2,1)+put("screenLow",-1.5,-3.3,1)+put("keyCabinet",-4.7,-4.44)+put("signOffice",-1.6,-4.44)
# kitchen
scene += put("kitchenRun",1.4,-4.1)+put("fridge",3.55,-4.1)+put("diningTable",1.4,-2.4)+put("waterCooler",-.7,-4.15)
for x in (1.0,1.8): scene += put("diningChair",x,-1.75,2)
# staff area
scene += put("rug",4.3,2.8)+put("sofaL",4.1,2.8)+put("tyreTable",4.45,3.0)+put("lockers",-3.0,4.0)+put("ppeStation",-4.6,4.0)
scene += put("poolTable",1.2,3.6)+put("tractorDisplay",-5.4,.2,1)+put("plant",-5.4,4.1)
# washroom, top right
scene += put("toiletCubicle",5.25,-3.6)+put("wallSolid",4.5,-1.9,0)+put("washbasin",4.5,-1.55)+b.move(I["signToilet"],4.5,.28,-1.85)
b.picture(scene,2000).save("room.png")
from PIL import Image
im=Image.open("room.png"); im.crop(im.convert("RGB").point(lambda v:v).getbbox()).save("example_room.png")
W_,H_=im.size; im.crop((int(W_*.04),int(H_*.2),int(W_*.96),int(H_*.8))).save("example_room.png")
