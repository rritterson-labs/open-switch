"""Static geometry, costs, mixed-rate service and source power. No hardware IO."""
from dataclasses import dataclass
from itertools import combinations
from math import asin, ceil, cos, log10, pi, sqrt
from tools.enclosure import EB, DK
from tools.market import ny

SHORT = "Short 2U"
VARIANTS = (SHORT, "Single 1U", "Dual 1U", "Single 2U", "Dual 2U", "OEM 2U")
SPLITTER = EB+"287807232235"
NEW = "https://www.fastcabling.com/product/industrial-95w-poe-splitter/"
LC = EB+"267868680440"
MPO = "https://www.umlink.com/mpo-mtp/mpo_mtp-adapter/mpo-adapter-mtp-adapter"
FANS = {1: (40,22,5.53,.60,14.9), 2: (60,26,11.83,.96,19.3)}
# Each rail clearance is a design assumption to check in the actual rack.
WIDTH = 420
HEIGHT = {1:40.5,2:80}
RADIUS = 30
SHORT_FAN = (60,25,19.3,1.0,22.0)


def fan(name):
    u,_,depth,_ = design(name)
    return SHORT_FAN if depth==244 else FANS[u]


@dataclass(frozen=True)
class Box:
    label: str
    x: float
    y: float
    w: float
    d: float
    h: float

    def overlaps(self, other):
        return (self.x < other.x+other.w and self.x+self.w > other.x and
                self.y < other.y+other.d and self.y+self.d > other.y)


def design(name):
    if name not in VARIANTS:
        raise ValueError(name)
    u = 1 if name.endswith("1U") else 2
    cards = 2 if name.startswith("Dual") else 1
    short = name in (SHORT, "OEM 2U")
    return u, cards, 244 if short else 396, 1 if short else (3 if u==1 else 2)


def boxes(name, card_height=30):
    """X from left, Y from rack face. Card envelope includes bracket width."""
    u,n,depth,nf = design(name)
    size,thick,*_ = fan(name)
    if depth==244:
        items = [Box("A",192,6,167.64,130,card_height+7),
                 Box("PD1",192,141,120,100,38),
                 Box("F1",349,217,60,25,60)]
    else:
        items = []
        for i,x in enumerate([0,290][:n]):
            items.append(Box("AB"[i],x,180,130,167.64,card_height+7))
            items.append(Box("PD"+str(i+1),160,128+126*i,100,120,38))
            for j in range(nf):
                items.append(Box(f"F{i*nf+j+1}",x+3+j*(size+2),depth-2-thick,size,thick,size))
    for i in range(n):
        for j in range(9):
            items.append(Box(f"{'AB'[i]}{j+1}",3+i*290+j*13,0,12,55,24))
    return items


def check(name, card_height=30):
    u,n,depth,_ = design(name)
    if depth==244 and card_height+7+20>HEIGHT[u]:
        raise ValueError("short inlet plenum blocked")
    parts = boxes(name,card_height)
    for a in parts:
        if min(a.x,a.y)<0 or a.x+a.w>WIDTH or a.y+a.d>depth or a.h>HEIGHT[u]:
            raise ValueError("out of bounds "+a.label)
    for a,b in combinations(parts,2):
        if a.overlaps(b):
            raise ValueError("collision "+a.label+" "+b.label)
    return parts


def routes(name, radius=RADIUS, boot=45, panel=55):
    """Minimum path estimates from ferrule planes, excluding service slack.
    Long chassis uses tangent mirrored arcs, with a transverse straight if needed.
    Short chassis uses a quarter turn. Neither implies a confirmed OEM fiber map.
    """
    _,n,depth,_ = design(name)
    if min(radius,boot,panel)<=0:
        raise ValueError("invalid bend allowance")
    out = []
    for i in range(n):
        for j in range(9):
            x = 9+13*j
            if depth==244:
                a,b = 192-boot-x-radius, 110-panel-radius
                if min(a,b)<0:
                    raise ValueError("short bend clearance")
                length = a+b+pi*radius/2
            else:
                dx = abs(65-x)
                gap = 180-boot-panel
                angle = asin(sqrt(min(1,dx/(4*radius))))*2
                span = 2*radius*sqrt(max(0,1-cos(angle)**2))
                if span>gap:
                    raise ValueError("long bend clearance")
                length = gap-span+2*angle*radius+max(0,dx-2*radius)
            out.append(round(boot+panel+length,1))
    return out


def operating(name, board=37.2, efficiency=(.90,.95,.90), fraction=.4):
    """Three efficiencies are splitter, cable and upstream supply respectively."""
    u,n,_,nf = design(name)
    _,_,cfm,watts,noise = fan(name)
    dc = board+1+nf*watts
    pd = dc/efficiency[0]
    pse = pd/efficiency[1]
    return (n*dc, n*pd, n*pse, n*pse/efficiency[2], noise+10*log10(n*nf),
            nf*cfm*fraction*.3048**2/.0025)


def schedule():
    # First two EPLs split, third bonded. Zero represents an idle.
    return tuple(v for i in range(4) for v in (0,1+i,5+i,9))


def check_service(clock):
    slots = schedule()
    for predicate in [lambda v,j=j:v==j for j in range(1,10)]+[
            lambda v,j=j:v>0 and (v-1)//4==j for j in range(3)]:
        hits = [i for i,v in enumerate(slots) if predicate(v)]
        if min(b-a for a,b in zip(hits,hits[1:]+[hits[0]+16]))<4:
            raise ValueError("probe spacing")
    for size in range(64,9217):
        for speed,gap in ((25,16),(100,4)):
            if clock*8*(size+20)<speed*10**9*1.0002*gap*ceil(size/192):
                raise ValueError("insufficient service")
    return True


def bom(name):
    u,n,depth,nf = design(name)
    short = depth==244
    cheap = name=="OEM 2U"
    return [
        ("0891G5" if cheap else "R2T7N",n,2160 if cheap else 4995,EB+("136290231644" if cheap else "133528614500")),
        ("LiteOn SATA 2242",n,699,EB+"187749001490"),
        ("Proof / imaging tools",1,1500,""),
        ("Auray RS-V-1U" if short else "StarTech CABSHELF116V",1,1799 if short else 4699,
         "https://www.bhphotovideo.com/c/product/1261093-REG/auray_rs_v_1u_one_space_vented_rack.html" if short else EB+"206567779596"),
        ("Master Flow GFS24X361P",1,1998,"https://www.homedepot.com/p/202191776"),
        ("Support, trim, retainers",1,1500+500*(n-1),""),
        ("Same Sky CFM-6025V-138-220-20",1,1019,DK+"same-sky-formerly-cui-devices/CFM-6025V-138-220-20/7605549") if short else
        ("Noctua NF-A4x20 FLX" if u==1 else "Noctua NF-A6x25 FLX",nf*n,1595 if u==1 else 1695,
         "https://www.quietpcusa.com/"+("Noctua-NF-A4x20-FLX-12V-Quiet-Fan-40mm" if u==1 else "Noctua-NF-A6x25-FLX-Quiet-Computer-Cooling-Fan-60mm")),
        ("Orion guard",nf*n,127 if u==1 else 141,DK+"orion-fans/"+("G40-2/2621280" if u==1 else "G60-4/2621283")),
        ("Baffles, seals and mesh",n,800,""),
        ("5721-23 open box",1,5500,SPLITTER),
        ("5721-23 new",n-1,11738,NEW),
        ("DC distribution / protection",n,1500,""),
        ("Tach monitor and cutoff",n,2500,""),
        ("Management and PoE leads",n,600,""),
        ("LC duplex pack of ten",n,1799,LC),
        ("MPO adapter UML-ADT-STD-MPO",n,330,MPO),
        ("Card link if dual",n-1,1500,""),
        ("Delivery across orders",1,3000,""),
        ("Other / required injector",1,0,""),
    ]


def cost(name):
    net = sum(q*c for _,q,c,_ in bom(name))
    return net, ny(net)


if __name__ == "__main__":
    for name in VARIANTS:
        check(name)
        paths = routes(name)
        print(name, cost(name), min(paths),max(paths), [round(x,2) for x in operating(name)])
