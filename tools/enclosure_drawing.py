"""Generate the concept drawing with python -m tools.enclosure_drawing."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from tools.enclosure import OUT, BOM, totals

ink,teal,orange,light,muted = "#103247","#087D77","#B45724","#E9F3F4","#496574"


def draw():
    page = Canvas(str(OUT/"enclosure-plan.pdf"),pagesize=(792,612),invariant=1)
    page.setTitle("Open Switch | R2T7N enclosure concept")
    def box(x,y,w,h,fill=light,edge=None):
        page.setFillColor(HexColor(fill))
        if edge:
            page.setStrokeColor(HexColor(edge))
        page.rect(x,612-y-h,w,h,stroke=int(bool(edge)),fill=1)
    def label(x,y,s,size=10,color=ink,bold=False):
        page.setFillColor(HexColor(color))
        face = "Helvetica-Bold" if bold else "Helvetica"
        page.setFont(face,size)
        assert x+page.stringWidth(s,face,size)<790, s
        page.drawString(x,612-y,s)
    def head(n,title):
        box(0,0,792,70,ink)
        label(30,23,"OPEN SWITCH    /    R2T7N     +     INTEGRATED ATOM",10,"#89E0CE",True)
        label(30,53,title,22,"#FFFFFF",True)
        label(677,45,f"REV A    /    0{n}",11,"#FFFFFF",True)
        box(28,575,736,1,teal)
        label(30,593,"CONCEPT ONLY     /     Confirm dimensions, power interface and standalone boot on the actual card before fabrication.",10,orange,True)
    def section(y,s,lines):
        label(398,y,s,12,teal,True)
        for j,line in enumerate(lines):
            label(398,y+17+j*13,line,10)
    head(1,"2U enclosure   /   mechanical layout")
    label(31,96,"PLAN     •     200 × 240 mm cover     /     rear at top",11,ink,True)
    # 1.38 PDF points per mm, origin at the rear left
    def part(x,y,w,h,fill,edge=ink):
        box(55+x*1.38,115+y*1.38,w*1.38,h*1.38,fill,edge)
    part(0,0,200,240,"#F1F7F7")
    for x in (10,72):
        part(x,1,60,26,ink)
        label(55+1.38*x+17,138,"EXHAUST",10,"#FFFFFF",True)
    part(10,27,122,37,"#CAEBE4",teal)
    label(108,181,"SEALED PLENUM",10,teal,True)
    part(15,240-4-167.64,111.15,167.64,"#D4E4F2")
    label(106,307,"Dell R2T7N",15,ink,True)
    label(99,325,"111.15 × 167.64 mm",11)
    label(101,343,"Heatsink facing up",10)
    for x in (103,151,199):
        for y in (225,360):
            box(x,y,3,29,teal)
            page.setFillColor(HexColor(teal))
            path=page.beginPath()
            path.moveTo(x-4,612-y)
            path.lineTo(x+7,612-y)
            path.lineTo(x+1.5,620-y)
            path.close()
            page.drawPath(path,stroke=0,fill=1)
    part(139,34,53,184,"#FAE9DA",orange)
    label(256,246,"DC leads",10,orange,True)
    label(256,262,"and fan",10,orange,True)
    label(256,278,"monitor",10,orange,True)
    label(254,136,"12 V IN",10,orange,True)
    part(5,236,131,4,ink)
    label(65,464,"FRONT    /    retain stock bracket",10,ink,True)
    label(31,495,"FRONT ELEVATION    /    schematic openings",10,ink,True)
    box(54,505,277,61,light,ink)
    box(68,511,248,24,"#CAEBE4",teal)
    label(111,527,"Screened intake above ports",10,teal,True)
    box(68,541,181,19,ink)
    label(84,554,"2 × MPO24    +    2 × RJ45",10,"#FFFFFF",True)
    section(101,"01   /   Rack and cable clearance",[
        "Reserve 2U. Use a 1U vented shelf as the floor. Set the enclosure",
        "near the center, with the adapter on the shelf beside it. Allow room",
        "for the power leads. Check rack door clearance with the actual fiber",
        "harness connected. Keep the first bend beyond its strain relief."])
    section(193,"02   /   Target geometry in millimeters",[
        "Hood 200 wide × 240 deep × 74 high, plus two 12 mounting feet.",
        "Rear wall allowance 1. Fans 60 × 60 × 26 on 62 centers. Allow 4",
        "at the front for bracket setback. This leaves 41.36 between the",
        "card end and fan pair for the transition and tolerances. Confirm",
        "the six-pin plug clears it. Keep both fan inlets unobstructed."])
    section(299,"03   /   One-sheet cutting stock",[
        "From 609.6 × 304.8 stock reserve 376 × 242 for the folded hood.",
        "Use the remainder for two 220 × 96 end blanks with tabs. Trim",
        "after a trial bend. Measure the rack lip, bracket tabs, board height",
        "and port locations before making cutouts. This sheet layout allows",
        "for trimming. It is not a hole template."])
    section(405,"04   /   Support and airflow",[
        "Secure the bracket and support the far PCB edge on insulated",
        "rails clear of components. Protect the exposed PCIe fingers. Tie",
        "the end plates to the shelf so the hood lifts off independently.",
        "Seal shelf vents below the plenum. Guide intake over both optics",
        "and the ASIC fins. Verify fin direction. Provide at least 2,500 mm²",
        "of net intake area after mesh. Use guards on both fan outlets."])
    label(397,545,"Arrows show airflow. Placement is provisional.",10,muted,True)
    page.showPage()
    head(2,"One-unit budget   /   click priced parts for sources")
    for x,t in [(31,"PHASE"),(106,"COMPONENT"),(311,"QTY"),(351,"USD"),(420,"BASIS"),(495,"CHECK")]:
        label(x,93,t,9,teal,True)
    for i,(g,name,q,c,url,note) in enumerate(BOM):
        y=113+i*18
        if i%2==0:
            box(28,y-12,736,18,light)
        for x,t in [(31,g),(106,name),(313,str(q)),(351,f"{q*c/100:.2f}"),(420,"Listing" if url else "Estimate"),(495,note)]:
            label(x,y,t,9,teal if url and x==106 else orange if not url and x==420 else ink,x==106)
        if url:
            page.linkURL(url,(106,612-y-2,300,612-y+10),relative=0)
    pre,add,full,left=totals()
    for j,(s,c) in enumerate([("AFTER PROOF  /  PRE-TAX",add),("FULL  /  PRE-TAX",pre),("FULL  /  NYC TAX INCL.",full),("TAXED HEADROOM",left)]):
        x=28+j*185
        box(x,402,181,54,ink)
        label(x+10,420,s,9,"#89E0CE",True)
        label(x+10,444,f"${c/100:.2f}",17,"#FFFFFF",True)
    label(30,482,"Purchase gates",12,teal,True)
    for j,s in enumerate([
        "1. Verify slot-free boot under forced cooling before cutting metal. Confirm connector keying, polarity, insulation and current ratings.",
        "2. Replace allowances with landed quotes. Include proof expenses and tooling once. Cap the taxable subtotal at $275.54 at 8.875%.",
        "3. Verify fan failure protection, at least 200 LFM at the heatsink, an inlet at or below 35 °C and no more than 60 W at the wall.",
        "4. Check loaded and startup noise against the R740 with HP fans at 30%. Repeat eight-link traffic tests under the closed hood."]):
        label(30,502+j*16,s,10)
    page.save()


if __name__ == "__main__":
    draw()
