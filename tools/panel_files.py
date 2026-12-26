"""Rebuild the layout booklet, mechanical envelopes and editable quotes."""
from tools.poe import VARIANTS, SHORT, WIDTH, HEIGHT, bom, check, design, operating, cost, routes
from tools.enclosure import OUT
from reportlab.pdfgen.canvas import Canvas
from math import acos, sin, cos, pi
from reportlab.lib.colors import HexColor
import xlsxwriter

NAVY,INK,BLUE,MINT,BRICK,AMBER,FAINT = (
    "#102C40","#193F52","#C1D9EE","#83DFCB","#AD442B","#FFD59B","#EDF4F5")


def color(key):
    return {"F":MINT,"P":AMBER}.get(key[0],BLUE if len(key)==1 else "#D5DEE4")


def cad():
    lines = ['// Envelopes only, millimeters. Origin at front left, z=0 inside floor.',
             '// A and B include bracket/support/clearance. Slim grey volumes are connector service spaces.',
             '// Choose true for a single layout or false for a comparison of four.',
             'single_view=false;', 'layout=0; // 0 short 2U, 1 single 1U, 2 dual 1U, 3 single 2U, 4 dual 2U',
             'show_cover=false;', 'module enclosure(k) {']
    for i,name in enumerate(VARIANTS[:5]):
        u,n,d,nf=design(name)
        lines.append(f'if(k=={i}) {{ // {name}')
        lines.append(f'color("slategray") translate([0,0,-1.5]) cube([420,{d},1.5]);')
        lines.append(f'if(show_cover) color([.5,.6,.7,.3]) translate([0,0,{HEIGHT[u]}]) cube([420,{d},.5]);')
        for b in check(name):
            c=color(b.label)
            rgb=[round(int(c[j:j+2],16)/255,3) for j in (1,3,5)]
            lines.append(f'color({rgb}) translate([{b.x},{b.y},0]) cube([{b.w},{b.d},{b.h}]); // {b.label}')
        lines.append("}")
    lines+=["}","if(single_view) enclosure(layout);",
            "else for (i=[1:4]) translate([((i-1)%2)*470,floor((i-1)/2)*460,0]) enclosure(i);"]
    (OUT/"poe-fit.scad").write_text("\n".join(lines)+"\n")


def workbook():
    book=xlsxwriter.Workbook(OUT/"poe-bom.xlsx")
    def sty(bg,fg=INK,bold=False,fmt="General"):
        return book.add_format(dict(font_size=10,valign="vcenter",bg_color=bg,font_color=fg,bold=bold,num_format=fmt))
    usd='"$"#,##0.00;[Red]("$"#,##0.00)'
    title=sty(NAVY,"#FFFFFF",True)
    blue=sty("#DEF1FF","#00528A",False,usd)
    plain=sty(FAINT)
    amount=sty(FAINT,fmt=usd)
    gold=sty(AMBER)
    hdr=sty(MINT,bold=True,fmt=usd)
    qty=sty("#DEF1FF","#00528A")
    summary=book.add_worksheet("Compare")
    summary.set_column(0,0,22)
    summary.set_column(1,6,16)
    summary.merge_range("A1:G1","OPEN SWITCH     /     PoE and internal fiber panel   •   Six one-unit estimates in USD",title)
    summary.set_row(0,32)
    summary.write_row("A3",["Model","Before tax","With tax","Room to cap","Wall W est.","Fan dBA est.","LFM at 40%"],title)
    for k,name in enumerate(VARIANTS):
        sh=book.add_worksheet(name)
        sh.set_landscape()
        sh.fit_to_pages(1,1)
        sh.freeze_panes(4,1)
        sh.hide_gridlines(2)
        for j,w in enumerate((36,10,15,16,18,31)):
            sh.set_column(j,j,w)
        sh.merge_range("A1:F1",name+"     /     Equipment budget   •   Edit blue cells   •   Taxable freight included",title)
        sh.set_row(0,28)
        sh.merge_range("A2:F2","Existing compatible PoE source assumed. Add required injector or extra fabrication in Other. Enter actual proof costs once.",plain)
        sh.write_row("A4",["Item","Qty","Unit USD","Extended","Price basis","Note"],title)
        for row,(label,q,c,url) in enumerate(bom(name),5):
            sh.write(row-1,0,label,plain)
            sh.write(row-1,1,q,qty)
            sh.write(row-1,2,c/100,blue)
            sh.write_formula(f"D{row}",f"=ROUND(B{row}*C{row},2)",amount,q*c/100)
            if url:
                sh.write_url(f"E{row}",url,string="Listing")
            else:
                sh.write(f"E{row}","Allowance",gold)
            sh.write(f"F{row}",{5:"Verify revision",6:"Confirm 2242 fit",14:"One open-box offer only",
                       15:"Second unit at list",19:"Eight jacks per board",20:"Check key orientation",
                       21:"Internal SR4 link counted"}.get(row,""),plain)
        sh.data_validation("B5:B23",dict(validate="integer",criteria=">=",value=0))
        sh.data_validation("C5:C23",dict(validate="decimal",criteria=">=",value=0))
        net,tax=cost(name)
        sh.write("A25","Provisional NYC rate",title)
        sh.write("B25",.08875,sty("#DEF1FF","#00528A",fmt="0.000%"))
        sh.data_validation("B25",dict(validate="decimal",criteria="between",minimum=0,maximum=1))
        sh.write("A29","Fanouts per card, excluded",plain)
        sh.write("B29",design(name)[1],qty)
        sh.write("C29",0,blue)
        sh.merge_range("E29:F29","Enter actual cable quote in C29",gold)
        sh.data_validation("C29",dict(validate="decimal",criteria=">=",value=0))
        for r,label,formula,value in [
            (26,"Equipment subtotal","SUM(D5:D23)",net),
            (27,"Delivered switch with tax","ROUND(D26*(1+B25),2)",tax),
            (28,"Remaining below $300","ROUND(299.99-D27,2)",29999-tax),
            (29,None,"ROUND(B29*C29,2)",0)]:
            if label:
                sh.write(f"A{r}",label,title)
            sh.write_formula(f"D{r}","="+formula,hdr,value/100)
        sh.write("A30","Including internal fanouts",title)
        sh.write_formula("D30",'=IF(C29>0,ROUND((D26+D29)*(1+B25),2),"QUOTE NEEDED")',hdr,"QUOTE NEEDED")
        sh.merge_range("A32:F32","External peer optics and breakout cables excluded. Dual includes one card-to-card jumper. All costs must be confirmed.",plain)
        summary.write_url(k+3,0,f"internal:'{name}'!A1",string=name)
        for j,v in enumerate((net,tax,29999-tax)):
            summary.write_formula(k+3,1+j,f"='{name}'!D{26+j}",amount,v/100)
        summary.write_row(k+3,4,[round(v,2) for v in operating(name)[3:]],plain)
    for j,t in enumerate([
            "Click a model for its editable BOM. The first five use the R2T7N. OEM 2U assumes the lower-priced 0891G5 fits.",
            "Hardware totals exclude optical fanouts. Each tab separately shows all-in cost once a fanout quote is entered.",
            "Existing Type 4 source assumed. Add any new injector in Other. No dedicated injector included in estimates.",
            "Power, fan-only noise and airflow are static model outputs. Changing prices or quantities does not resize the design.",
            "40% of free airflow modeled at the heatsink. Wall estimate assumes 90% splitter, 95% cable and 90% PSE efficiency.",
            "See poe-panel.md for measurement gates, exact dimensions, dual-card limits and connector qualifications."]):
        summary.merge_range(11+j,0,11+j,6,t,plain)
        summary.set_row(11+j,22)
    summary.hide_gridlines(2)
    summary.set_landscape()
    summary.fit_to_pages(1,1)
    book.close()


def booklet():
    p=Canvas(str(OUT/"poe-layouts.pdf"),pagesize=(792,612),invariant=1)
    p.setTitle("Open Switch | PoE and optical patch panel | fit study")
    def rect(x,y,w,h,c,outline=None):
        p.setFillColor(HexColor(c))
        if outline:
            p.setStrokeColor(HexColor(outline))
        p.rect(x,612-y-h,w,h,fill=1,stroke=int(bool(outline)))
    def text(x,y,s,pt=10,c=INK,bold=False):
        font="Helvetica-Bold" if bold else "Helvetica"
        assert x+p.stringWidth(s,font,pt)<785,s
        p.setFillColor(HexColor(c))
        p.setFont(font,pt)
        p.drawString(x,612-y,s)
    for idx,name in enumerate(VARIANTS[:5],1):
        u,n,d,nf=design(name)
        dc,pd,pse,wall,db,lfm=operating(name)
        net,tax=cost(name)
        rect(0,0,792,70,NAVY)
        text(25,24,"OPEN SWITCH    /    POWER OVER ETHERNET     +     OPTICAL PATCH PANEL",10,MINT,True)
        text(25,53,name+"   /   "+("16 × 25G with internal SR4 link" if n==2 else "8 × 25G and 1 × 100G"),20,"#FFFFFF",True)
        text(691,41,f"B    /    0{idx}",13,"#FFFFFF",True)
        text(25,94,f"PLAN    /    420 × {d} mm working area    /    rear exhaust at top",10,INK,True)
        rect(25,107,420,d,FAINT,NAVY)
        for b in check(name):
            x,y=25+b.x,107+d-b.y-b.d
            rect(x,y,b.w,b.d,color(b.label),INK)
            if len(b.label)==1:
                text(x+12,y+35,"CARD "+b.label,13,NAVY,True)
                text(x+12,y+54,"R2T7N",11)
                text(x+12,y+70,"167.64 × 111.15",10)
                text(x+12,y+94,"Ports face "+("left" if d==244 else "front"),10,INK,True)
            elif b.label[0]=="P":
                text(x+10,y+29,"PoE "+b.label[-1],12,INK,True)
                text(x+10,y+47,"5721-23",10)
                text(x+10,y+64,"120 × 100 × 35",10)
            elif b.label[0]=="F":
                text(x+10,y+15,b.label,9,NAVY,True)
            else:
                rect(x,y+b.d-10,b.w,10,(NAVY if n==2 else BRICK) if b.label[-1]=="9" else teal)
        # Cable centerlines in rack coordinates. Amber is the bonded group.
        p.setLineWidth(.8)
        for i in range(n):
            for j in range(9):
                x = 9+13*j
                points = [(x,55)]
                if d==244:
                    points += [(x+30-30*cos(a*pi/40),80+30*sin(a*pi/40)) for a in range(21)]
                    points.append((192,110))
                else:
                    angle = acos(1-abs(65-x)/60)
                    side = 1 if x<65 else -1
                    bend = [(x+side*30*(1-cos(a*angle/20)),95-30*sin(angle)+30*sin(a*angle/20)) for a in range(21)]
                    points += bend+[(x+65-xx,190-yy) for xx,yy in reversed(bend)]+[(65,180)]
                p.setStrokeColor(HexColor(teal if j<8 else BRICK))
                path=p.beginPath()
                for k,(xx,yy) in enumerate(points):
                    (path.lineTo if k else path.moveTo)(25+i*290+xx,612-107-d+yy)
                p.drawPath(path)
        if n==2:
            p.setStrokeColor(HexColor(BRICK))
            p.setLineWidth(1.6)
            # Dashed logical connection. Physical join uses longer tails.
            p.setDash(3,3)
            p.line(138,612-107-d+55,428,612-107-d+55)
            p.setDash()
            p.setLineWidth(.8)
            text(165,107+d-67,"SR4 jumper (schematic)",10,INK,True)
        else:
            text(172,107+d-67,"Indicative fiber paths",10,INK,True)
        text(25,107+d+16,"FRONT    /    shaded slots include 55 mm for connectors and boots",9,INK,True)
        if d==244:
            text(25,396,"SHORT CHASSIS    /    top view of airflow",11,INK,True)
            for j,s in enumerate(["The card faces the left fiber bay. Use a screened inlet above",
                                  "the PCB. Keep a 20 mm upper plenum for the optics and ASIC",
                                  "fins, then turn the exhaust toward the rear fan. Cool the PoE",
                                  "module separately. Verify the power plug clears the duct.",
                                  "The 0891G5 variant assumes the same envelope and support."]):
                text(25,418+15*j,s)
        text(473,95,"FRONT PANEL    /    customer view",10,INK,True)
        scale=.68
        rect(473,107,420*scale,(HEIGHT[u]+2)*scale,NAVY)
        for i in range(n):
            for j in range(9):
                xx=473+(3+i*290+j*13)*scale
                yy=107+((HEIGHT[u]+2)*.5-11)*scale
                rect(xx,yy,7,15,MINT if j<8 else ("#586F82" if n==2 else "#F39860"))
                if j<8:
                    rect(xx+1.5,yy+2,4,4,NAVY)
                    rect(xx+1.5,yy+9,4,4,NAVY)
            text(473+i*197,178,"AB"[i]+"1-8   +   "+("cap" if n==2 else "UA"),9,INK,True)
        text(473,200,"Aqua   LC duplex     /     Grey   capped, SR4 used inside" if n==2 else "Aqua   LC duplex     /     Orange   MPO-12 SR4",10,INK,True)
        text(473,217,"Reserve the center gap for screened ventilation.",10)
        text(473,232,"Adapter centers on 13 mm pitch. Verify cutouts on samples.",10)
        text(473,263,"FIT CONDITIONS",10,teal,True)
        for j,s in enumerate([f"Inside height {HEIGHT[u]} mm. Allow 7 mm for supports and gaps.",
             f"Card assembly limit {HEIGHT[u]-7-(20 if d==244 else 0)} mm including heatsink and plugs.",
             f"{nf*n} fans at {40 if u==1 else 60} mm. Check screw heads and tolerances.",
             f"Panel paths {min(routes(name)):.0f}–{max(routes(name)):.0f} mm before slack, 30 mm bend target.",
             "Confirm exits, latches, fanout body and service access.",
             "Use a separate, protected 12 V feed for each card."]):
            text(473,281+15*j,s,10)
        text(473,389,"MODEL    /    measurements pending",10,teal,True)
        for j,s in enumerate([f"Board branches incl. cooling     {dc:.2f} W DC",
                              f"PoE switch output     {pse:.2f} W      /      wall     {wall:.2f} W",
                              f"Fans alone     {db:.1f} dBA      /      local flow     {lfm:.0f} LFM",
                              f"Pre-tax     ${net/100:.2f}      /      NYC estimate     ${tax/100:.2f}",
                              "Excludes breakout harnesses. Existing PoE source assumed."]):
            text(473,409+16*j,s,10)
        if d==244:
            text(473,524,f"0891G5 sensitivity   ${cost('OEM 2U')[1]/100:.2f} with tax, unverified fit",10,INK,True)
        text(473,503,("FAIL    /    exceeds power and cost" if n==2 else "HOLD    /    over budget at modeled tax"),12,BRICK,True)
        rect(25,545,737,1,teal)
        text(25,563,"REV B    /    Packaging study only. Dimensions in mm. No connector holes, wiring or drilling approved.",10,INK,True)
        text(25,581,"One splitter per card. Source, splitter and cable losses included. Airflow assumes 40% of free delivery through each local 100 × 25 mm duct.",9)
        p.showPage()
    p.save()


teal="#086D69"


def faceplates():
    """One SVG drawing sheet, nominal mm, no CNC toolpaths."""
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="460mm" height="440mm" viewBox="0 0 460 440">',
             '<rect width="460" height="440" fill="white"/>',
             '<g font-family="sans-serif" fill="#103247" font-size="4">',
             '<text x="20" y="11" font-weight="bold">OPEN SWITCH    /    FRONT INSERTS    •    1:1 nominal mm    /    print at actual size</text>',
             '<text x="20" y="18">Dry fit templates only. Blue is the LC body allowance. Orange is the SR4 adapter envelope. Grey is a blank.</text>']
    for k,(u,n,y) in enumerate([(1,1,35),(1,2,108),(2,1,181),(2,2,296)]):
        h=HEIGHT[u]
        lines += [f'<text x="20" y="{y-4}" font-weight="bold">{u}U    /    {n} card{"s" if n==2 else ""}    /    420 × {h}    /    centers from left edge</text>',
                  f'<g transform="translate(20,{y})">',
                  f'<rect width="420" height="{h}" fill="#f7faf9" stroke="#103247" stroke-width=".3"/>']
        for i in range(n):
            for j in range(9):
                x=9+290*i+13*j
                label="AB"[i]+str(j+1) if j<8 else ("U" if n==1 else "—")
                lines.append(f'<g transform="translate({x},{h/2})" text-anchor="middle">')
                if j<8:
                    lines += ['<rect x="-4.8" y="-6.7" width="9.6" height="13.4" fill="#bedeee" stroke="#103247" stroke-width=".2"/>',
                              '<circle cy="-9" r="1.1"/><circle cy="9" r="1.1"/>']
                else:
                    lines.append('<rect x="-6" y="-12" width="12" height="24" fill="'+('#f0b070' if n==1 else '#c0c5c9')+'"/>')
                lines.append(f'<text y="17" font-size="3.4">{label}</text></g>')
        width=160 if n==2 else 218
        height=36 if u==1 else 54
        lines.append(f'<rect x="126" y="{(h-height)/2}" width="{width}" height="{height}" fill="#acf0da" stroke="#086d69" stroke-width=".3"/>')
        lines.append(f'<text x="133" y="{h/2}">Screened intake zone    /    {width} × {height} mm</text></g>')
    lines += ['<path d="M20 393v4h100v-4" stroke="#103247" fill="none" stroke-width=".3"/>',
              '<text x="20" y="403">100 mm scale check</text>',
              '<text x="20" y="415">LC centers at x = 9 + 13j mm for j = 0…7. Add 290 for B. Hole centers ±9 vertically. Check actual adapter tolerances.</text>',
              '<text x="20" y="424">Do not cut from this sheet. Insert only, excluding rack ears, supports and return flanges. Validate net open area and stiffness.</text>',
              '</g></svg>']
    (OUT/"poe-faceplates.svg").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    cad()
    workbook()
    booklet()
    faceplates()
