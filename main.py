import os, zlib, struct, math

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i+1], buf[i+2] = c
        else:
            t = a / 255.0
            buf[i] = int(buf[i] * (1-t) + c[0] * t)
            buf[i+1] = int(buf[i+1] * (1-t) + c[1] * t)
            buf[i+2] = int(buf[i+2] * (1-t) + c[2] * t)

def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0,y0), min(H,y1)):
        for x in range(max(0,x0), min(W,x1)):
            px(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy-ry), int(cy+ry)+1):
        for x in range(int(cx-rx), int(cx+rx)+1):
            if rx and ry and ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                px(x, y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def poly(pts, c, a=255):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1])+1)):
                px(x, y, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps
        circle(int(x1+(x2-x1)*t), int(y1+(y2-y1)*t), max(1,w//2), c, a)

def rrect(x0,y0,x1,y1,r,c,a=255):
    rect(x0+r,y0,x1-r,y1,c,a); rect(x0,y0+r,x1,y1-r,c,a)
    for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx,cy,r,c,a)

def outline_ellipse(cx,cy,rx,ry,w,c):
    for deg in range(360):
        t=math.radians(deg)
        circle(int(cx+rx*math.cos(t)), int(cy+ry*math.sin(t)), w, c)

# palette
NAVY=(16,24,52); NAVY2=(28,42,78); WALL=(38,58,96); SHELF=(150,196,220)
SHELF_D=(84,124,158); CREAM=(255,243,214); EGG=(255,246,222); EGG_SH=(238,214,170)
RED=(226,48,52); ORANGE=(245,132,38); YELLOW=(255,196,48); GREEN=(64,178,84)
TEAL=(36,178,178); PINK=(244,114,160); PURPLE=(132,92,210); BROWN=(122,76,42)
DARK=(24,22,38); WHITE=(255,255,255); WARM=(255,214,110); MILK=(240,248,255)
CHEESE=(255,190,44); CHEESE_D=(232,150,28)

# background gradient
for y in range(H):
    t=y/H
    c=(int(NAVY[0]*(1-t)+NAVY2[0]*t), int(NAVY[1]*(1-t)+NAVY2[1]*t), int(NAVY[2]*(1-t)+NAVY2[2]*t))
    rect(0,y,W,y+1,c)
# fridge walls / frame
rect(24,20,1000,1004,(70,96,132))
rect(44,40,980,984,WALL)
# cold mist blobs
for cx,cy,rx,ry in [(180,180,150,42),(520,120,180,36),(300,470,190,40),(700,430,150,34),(200,760,170,38)]:
    ellipse(cx,cy,rx,ry,(170,214,240),36)
# back-wall tile grid so no bare dark gaps between shelves
for gx in range(44, 850, 92):
    line(gx,40,gx,984,3,(52,76,116))
for gy in range(40, 985, 92):
    line(44,gy,850,gy,3,(52,76,116))
# sticky notes + hanging herb bundle on the back wall (no words)
for nx,ny,nc in [(96,392,YELLOW),(150,404,PINK),(700,392,(150,230,170)),(470,392,YELLOW)]:
    rrect(nx,ny,nx+44,ny+44,4,nc)
    line(nx+9,ny+15,nx+35,ny+15,4,DARK); line(nx+9,ny+27,nx+29,ny+27,4,DARK)
line(262,360,262,404,5,BROWN)
for dx in (-24,-8,8,24):
    ellipse(262+dx,428,15,30,GREEN)
# string of small cold fairy lights across the top
for i in range(9):
    fx=90+i*92; fy=76+int(26*math.sin(i*1.1))
    if i: line(fx-92,76+int(26*math.sin((i-1)*1.1)),fx,fy,3,(90,120,160))
    circle(fx,fy+12,9,[YELLOW,PINK,TEAL,ORANGE][i%4])

# door opening right: warm light wedge
poly([(846,40),(980,40),(980,984),(760,984),(820,520)],(255,226,150))
poly([(846,40),(980,40),(980,984),(880,984),(880,300)],(255,242,190))
# light rays into room
poly([(860,180),(980,120),(980,300),(700,420)],WARM,70)
poly([(850,560),(980,520),(980,760),(660,860)],WARM,62)
poly([(840,850),(980,820),(980,984),(620,984)],WARM,55)
# door edge + handle
line(846,40,760,984,14,(210,228,242))
line(846,40,760,984,5,(120,150,180))
rrect(812,430,838,610,12,(220,234,246))
# door shelves silhouettes in light
for yy in (210,430,650):
    rect(900,yy,980,yy+16,(232,196,120))
    rrect(918,yy-74,952,yy,10,(244,150,90))
    rrect(956,yy-58,980,yy,8,(120,190,150))

# hanging bulb top centre-left
line(430,40,430,104,6,DARK)
for r,a in [(150,26),(112,38),(76,52)]:
    circle(430,150,r,WARM,a)
circle(430,150,46,(255,232,160))
circle(430,150,30,(255,250,214))
rrect(414,96,446,122,6,(90,90,110))
line(412,142,448,142,5,ORANGE); line(418,160,442,160,5,ORANGE)

# clock showing 3:00
circle(650,150,78,(245,248,255)); circle(650,150,78,(0,0,0),0)
outline_ellipse(650,150,78,78,7,RED)
for deg in range(0,360,30):
    t=math.radians(deg)
    line(int(650+60*math.cos(t)),int(150+60*math.sin(t)),int(650+70*math.cos(t)),int(150+70*math.sin(t)),5,DARK)
line(650,150,650,98,9,DARK)          # minute up
line(650,150,700,150,11,DARK)        # hour at 3
circle(650,150,10,RED)

def shelf(y):
    rect(54,y,846,y+18,SHELF); rect(54,y+18,846,y+30,SHELF_D)
    for x in range(80,840,64):
        rect(x,y+4,x+34,y+9,(205,232,248))

def jar(x,y,w,h,c,lid,face="sleep"):
    rrect(x,y-h,x+w,y,14,c)
    rrect(x-3,y-h-18,x+w+3,y-h+4,7,lid)
    ellipse(x+w//2,y-h//2,w//3,h//4,WHITE,70)
    if face=="sleep":
        line(x+w//2-18,y-h//2,x+w//2-4,y-h//2,5,DARK)
        line(x+w//2+6,y-h//2,x+w//2+20,y-h//2,5,DARK)
        ellipse(x+w//2,y-h//2+20,8,6,DARK)
    elif face=="awake":
        circle(x+w//2-14,y-h//2,6,DARK); circle(x+w//2+16,y-h//2,6,DARK)
        ellipse(x+w//2,y-h//2+20,9,11,DARK)

def bottle(x,y,w,h,c,label):
    rrect(x,y-h+44,x+w,y,12,c)
    poly([(x+8,y-h+48),(x+w//2-12,y-h),(x+w//2+12,y-h),(x+w-8,y-h+48)],c)
    rrect(x+w//2-14,y-h-16,x+w//2+14,y-h+4,5,RED)
    rrect(x+8,y-h+92,x+w-8,y-34,8,label)
    circle(x+w//2,y-h+122,14,WHITE,180)

def can(x,y,w,h,c):
    rrect(x,y-h,x+w,y,10,c); ellipse(x+w//2,y-h,w//2,10,(210,220,230))
    rect(x+8,y-h+34,x+w-8,y-h+58,WHITE)
    circle(x+w//2,y-h+46,11,c)

def face_sleep(cx,cy,s=1):
    line(int(cx-20*s),cy,int(cx-6*s),cy,5,DARK)
    line(int(cx+8*s),cy,int(cx+22*s),cy,5,DARK)
    ellipse(cx,cy+int(16*s),int(8*s),int(6*s),DARK)
    circle(int(cx-30*s),cy+int(12*s),int(9*s),PINK,110)
    circle(int(cx+32*s),cy+int(12*s),int(9*s),PINK,110)

def zzz(x,y,s=1):
    for i in range(3):
        xx=x+i*26*s; yy=y-i*30*s; w=int((20+i*7)*s); h=int((16+i*6)*s)
        line(xx,yy,xx+w,yy,5,(180,220,255)); line(xx+w,yy,xx,yy+h,5,(180,220,255)); line(xx,yy+h,xx+w,yy+h,5,(180,220,255))

# TOP SHELF y=330
shelf(330)
jar(70,330,86,150,(226,64,84),YELLOW)
jar(168,330,74,118,(120,200,90),RED)
bottle(256,330,70,190,RED,CREAM)
can(340,330,64,132,TEAL); can(412,330,64,112,PURPLE)
# broccoli
rect(510,286,536,330,(150,210,130))
for cx,cy,r in [(492,268,34),(528,246,40),(562,270,34),(524,282,36)]:
    circle(cx,cy,r,GREEN)
face_sleep(524,268,1)
# grapes
for cx,cy in [(618,250),(648,244),(678,252),(632,282),(664,282),(648,312)]:
    circle(cx,cy,24,PURPLE); circle(cx-7,cy-8,7,WHITE,150)
line(648,226,664,202,7,BROWN); ellipse(682,206,24,12,GREEN)
# lemon + lime
ellipse(744,292,44,34,YELLOW); face_sleep(744,288,1)
ellipse(806,300,34,28,(140,220,80))

# MIDDLE SHELF y=590
shelf(590)
# leftover container
rrect(66,500,196,590,16,(190,226,244)); rrect(58,478,204,508,12,TEAL)
ellipse(130,544,42,24,(245,170,90)); face_sleep(130,540,1)
jar(216,590,80,142,(245,150,52),TEAL)
bottle(312,590,66,176,GREEN,CREAM)
can(394,590,62,122,ORANGE)
# cake slice on plate
ellipse(520,582,78,16,(220,234,246))
poly([(462,578),(560,578),(560,500)],(255,238,214))
poly([(462,578),(560,500),(560,528),(492,578)],PINK)
circle(552,492,18,RED); line(552,478,566,458,5,GREEN)
face_sleep(528,548,1)
# pickles jar tall
jar(612,590,78,168,(96,170,80),YELLOW,"awake")
# yogurt cups stack
for i,c in enumerate([PINK,TEAL,YELLOW]):
    yy=590-i*44
    poly([(712,yy),(792,yy),(782,yy-42),(722,yy-42)],c)
    ellipse(752,yy-42,36,9,WHITE)

# tomato + onion filling the middle-shelf gap
circle(478,548,42,RED); ellipse(462,530,16,12,WHITE,120)
poly([(478,508),(458,486),(478,496),(498,484)],GREEN)
face_sleep(478,548,1)
ellipse(688,552,36,40,(238,220,250)); ellipse(688,552,24,30,(214,188,240))
line(688,514,700,492,6,GREEN); face_sleep(688,552,1)
# cheese half-awake peeking out, middle-right, big and clear
poly([(742,590),(862,590),(862,448)],CHEESE)
poly([(742,590),(862,448),(862,590)],CHEESE)
line(742,590,862,448,7,CHEESE_D)
for cx,cy,r in [(820,536,19),(788,566,13),(840,492,12),(806,512,9)]:
    circle(cx,cy,r,CHEESE_D)
circle(812,520,10,DARK); circle(815,516,3,WHITE)   # one open eye
line(762,522,784,522,7,DARK)                        # other eye shut
ellipse(800,552,11,8,DARK)
circle(768,546,10,PINK,110)

# BOTTOM floor shelf
shelf(930)
rect(54,960,846,984,(52,76,112))
# supporting foods bottom-left / back row
jar(64,930,78,132,(210,90,160),TEAL)
bottle(156,930,62,164,(245,190,60),RED)
can(232,930,58,108,RED)
# butter dish
rrect(306,884,404,930,10,(220,234,246)); rrect(322,852,388,892,10,(255,232,140)); face_sleep(355,872,1)
# sausage links
for i in range(3):
    ellipse(452+i*8,896-i*26,52,20,(196,92,70))
face_sleep(452,884,1)
# carrot bunch right-back
for dx in (-26,0,26):
    poly([(566+dx,930),(592+dx,930),(579+dx,842)],ORANGE)
    line(579+dx,846,566+dx,812,7,GREEN); line(579+dx,846,594+dx,810,7,GREEN)
face_sleep(579,884,1)

# milk-carton guard, left foreground, asleep on duty
# body
poly([(96,930),(196,930),(196,742),(146,692),(96,742)],MILK)
poly([(96,742),(146,692),(196,742)],(190,220,248))
rect(96,800,196,930,(214,236,252))
poly([(96,742),(196,742),(196,800),(96,800)],(96,170,240))
circle(146,772,24,WHITE); ellipse(146,772,15,19,(120,190,250))
# guard cap
poly([(104,724),(188,724),(168,688),(124,688)],(36,72,150))
rect(96,718,196,736,(24,52,116)); circle(146,704,10,YELLOW)
# sleeping face
face_sleep(146,838,1)
zzz(206,742,1)
# arms drooping + dropped flashlight
line(100,828,66,884,15,MILK); line(192,828,228,880,15,MILK)
circle(64,888,13,MILK); circle(230,884,13,MILK)
poly([(238,908),(292,884),(306,906),(252,930)],YELLOW)
circle(300,895,13,(255,240,170)); poly([(306,882),(372,858),(372,924),(306,908)],WARM,52)
# feet
ellipse(118,938,26,11,DARK); ellipse(176,938,26,11,DARK)

# open egg carton, centre-left foreground
poly([(252,930),(520,930),(492,838),(282,838)],(196,150,96))
poly([(252,930),(520,930),(506,884),(266,884)],(168,120,70))
for i in range(4):
    x=292+i*56
    poly([(x,884),(x+30,884),(x+15,842)],(214,170,110))
# lid flipped back
poly([(282,842),(492,842),(520,742),(312,742)],(214,170,110))
poly([(312,742),(520,742),(506,776),(326,776)],(186,140,84))
for i in range(4):
    ellipse(356+i*44,806,20,13,(160,116,66))
# two eggs still asleep inside carton
for cx in (330,442):
    ellipse(cx,842,34,42,EGG); face_sleep(cx,842,1); zzz(cx+38,792,0)

# dotted escape path footprints
for i,(x,y) in enumerate([(520,918),(566,902),(612,918),(656,898),(700,914),(742,892)]):
    ellipse(x,y,15,8,(255,240,200),150)

def egg(cx,cy,rx,ry,mood="run"):
    ellipse(cx+6,cy+ry-4,rx,14,(0,0,0),70)      # shadow
    ellipse(cx,cy,rx,ry,EGG)
    ellipse(cx-rx//3,cy-ry//3,rx//3,ry//3,WHITE,150)
    ellipse(cx+rx//2,cy+ry//2,rx//3,ry//3,EGG_SH,90)
    # feet mid-step
    ellipse(cx-rx//2,cy+ry+8,18,9,ORANGE)
    ellipse(cx+rx//2,cy+ry-2,18,9,ORANGE)
    if mood=="shush":
        circle(cx-16,cy-8,7,DARK); circle(cx+18,cy-8,7,DARK)
        circle(cx-14,cy-11,2,WHITE); circle(cx+20,cy-11,2,WHITE)
        ellipse(cx+2,cy+18,8,10,DARK)
        line(cx+34,cy+34,cx+8,cy+16,11,EGG_SH)   # finger to lips
        circle(cx+6,cy+14,8,EGG_SH)
    elif mood=="scared":
        circle(cx-16,cy-10,9,WHITE); circle(cx+18,cy-10,9,WHITE)
        circle(cx-12,cy-10,4,DARK); circle(cx+22,cy-10,4,DARK)
        ellipse(cx+2,cy+20,11,8,DARK)
        line(cx-28,cy-30,cx-8,cy-22,6,DARK); line(cx+30,cy-30,cx+12,cy-22,6,DARK)
    elif mood=="sleepy":
        face_sleep(cx,cy-4,1)
    else:  # determined leader / runner
        circle(cx-16,cy-8,7,DARK); circle(cx+20,cy-8,7,DARK)
        circle(cx-14,cy-11,2,WHITE); circle(cx+22,cy-11,2,WHITE)
        line(cx-28,cy-26,cx-6,cy-18,7,DARK); line(cx+34,cy-26,cx+12,cy-18,7,DARK)
        line(cx-8,cy+22,cx+18,cy+16,6,DARK)
    circle(cx-rx+14,cy+14,10,PINK,100); circle(cx+rx-12,cy+14,10,PINK,100)

# warm light pool on the floor where they are headed
ellipse(730,922,190,34,WARM,80)
ellipse(730,922,120,22,(255,238,180),90)
# five escaping eggs, spread diagonal toward door light (back to front)
egg(486,776,40,52,"sleepy")                       # baby, just out
zzz(528,724,0)
# tiny suitcase for baby
rrect(522,812,574,854,8,TEAL); line(538,812,538,798,6,BROWN); line(558,812,558,798,6,BROWN); line(538,798,558,798,6,BROWN)
rect(522,830,574,838,YELLOW)
egg(578,696,48,62,"scared")
egg(672,756,52,68,"shush")
# shusher arm raised toward the guard: quiet!
line(626,776,574,748,12,EGG_SH); circle(570,746,11,EGG_SH)
egg(578,878,47,59,"run")
# small scarf on runner, below the chin
poly([(540,902),(618,902),(606,924),(552,924)],TEAL)
poly([(556,920),(580,920),(572,956),(548,948)],TEAL)

# LEADER front-right, biggest, red bandana + bindle
egg(756,820,66,86,"run")
# bandana
poly([(692,782),(820,782),(796,724),(716,724)],RED)
ellipse(756,756,64,34,RED)
rect(690,768,822,790,RED)
circle(716,742,7,WHITE); circle(756,732,7,WHITE); circle(794,744,7,WHITE)
poly([(820,776),(862,800),(824,812)],RED)          # knot tails
poly([(820,790),(856,830),(818,820)],(196,36,44))
# bindle: stick over shoulder + checked cloth sack tied at the end
line(688,904,846,664,11,BROWN)
ellipse(872,642,56,52,(232,178,92))
ellipse(850,622,24,18,(250,210,140))
rrect(848,640,892,678,8,(196,92,70))
line(848,659,892,659,4,(150,64,48)); line(870,640,870,678,4,(150,64,48))
poly([(842,686),(902,686),(872,722)],(214,158,78))
line(846,664,898,700,7,BROWN)
circle(846,664,11,BROWN)
# leader arm gripping stick
line(800,852,820,780,14,EGG_SH); circle(822,776,12,EGG_SH)
# other arm waving followers on
line(700,848,648,812,14,EGG_SH); circle(644,808,12,EGG_SH)

# motion lines trailing behind the runners
for x,y in [(500,660),(596,820),(520,880)]:
    line(x-44,y,x-8,y,7,(200,228,255)); line(x-52,y+22,x-16,y+22,7,(200,228,255))

# sparkle stars in cold air
for cx,cy in [(120,120),(300,150),(560,90),(760,250),(180,420),(470,430),(90,640),(640,640)]:
    line(cx-12,cy,cx+12,cy,4,(210,238,255)); line(cx,cy-12,cx,cy+12,4,(210,238,255))

# vignette corners
for cx,cy in [(0,0),(1024,0),(0,1024),(1024,1024)]:
    ellipse(cx,cy,300,300,(6,8,24),52)

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"), "wb") as f:
        f.write(png)
except Exception:
    pass
print("wrote", len(png), "bytes")
