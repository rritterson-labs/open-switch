"""Run python -m tools.enclosure with reportlab and xlsxwriter installed."""
from pathlib import Path
from tools.market import ny
from tools.budget import LIMIT

OUT = Path(__file__).resolve().parents[1]/"docs"
DK = "https://www.digikey.com/en/products/detail/"
EB = "https://www.ebay.com/itm/"
# Group, item, quantity, unit cents, source or blank for estimates, purchase check
BOM = [
    ("Proof", "Dell R2T7N", 1, 4995, EB+"133528614500", "Confirm VPD, bracket and independent cold boot"),
    ("Proof", "LiteOn LST-16S9G", 1, 699, EB+"187749001490", "SATA 2242 only if socket and screw match"),
    ("Proof", "Imaging and test tooling", 1, 1500, "", "Replace with actual cost incl. any test cable"),
    ("Rack", "Auray RS-V-1U shelf", 1, 1799, "https://www.bhphotovideo.com/c/product/1261093-REG/auray_rs_v_1u_one_space_vented_rack.html", "Reserve two rack spaces including hood"),
    ("Rack", "M-D 56064 aluminum sheet", 1, 1598, "https://www.homedepot.com/p/202091748", "12 × 24 in for hood and both end plates"),
    ("Rack", "Support hardware kit", 1, 1500, "", "Insulators, angles, rails, fasteners, edge trim"),
    ("Air", "Noctua NF-A6x25 FLX", 2, 1695, "https://www.quietpcusa.com/Noctua-NF-A6x25-FLX-Quiet-Computer-Cooling-Fan-60mm", "12 V fixed, 3 wires, independent tach leads"),
    ("Air", "Orion G60-4", 2, 141, DK+"orion-fans/G60-4/2621283", "Rear exhaust guards, verify holes and hardware"),
    ("Air", "Duct and front intake", 1, 800, "", "Insulating baffles, seals, intake mesh"),
    ("Power", "Mean Well GST60A12-P1J", 1, 1940, DK+"mean-well-usa-inc/GST60A12-P1J/7703712", "External 12 V 5 A supply, 5.5 × 2.1 mm"),
    ("Power", "Switchcraft 721A", 1, 506, DK+"switchcraft-inc/721A/8571716", "5 A panel jack, check fit and chassis isolation"),
    ("Power", "US AC cord", 1, 800, "", "Grounded C13 cord, verify length to PDU"),
    ("Power", "Protected DC distribution", 1, 1500, "", "Six-pin mate, wire, branch protection, clamps"),
    ("Power", "Fan monitor and thermal trip", 1, 2500, "", "Dual tach, independent cutoff, verify DC rating"),
    ("Delivery", "All orders", 1, 3000, "", "Replace with sum of actual delivery charges"),
    ("Other", "Unlisted expenses", 1, 0, "", "License, rework, custom tools, additional fixtures"),
]


def totals():
    pre = sum(q*c for _, _, q, c, *_ in BOM)
    proof = sum(q*c for g, _, q, c, *_ in BOM if g == "Proof")
    return pre, pre-proof, ny(pre), LIMIT-1-ny(pre)


def workbook():
    import xlsxwriter
    book = xlsxwriter.Workbook(OUT/"enclosure-bom.xlsx")
    sh = book.add_worksheet("Build")
    sh.hide_gridlines(2)
    sh.freeze_panes(4,2)
    sh.set_landscape()
    sh.fit_to_pages(1,1)
    sh.set_paper(1)
    for i,w in enumerate((13,32,8,12,13,13,54)):
        sh.set_column(i,i,w)
    def style(bg, fg="#183445", bold=False, fmt="General"):
        return book.add_format(dict(bg_color=bg,font_color=fg,bold=bold,font_size=10,
                                   num_format=fmt,valign="vcenter"))
    cash = '"$"#,##0.00;[Red]("$"#,##0.00)'
    title = style("#103247","white",True)
    price = style("#E1F2FF","#005C98",False,cash)
    qty = style("#E1F2FF","#005C98")
    sh.merge_range("A1:G1","OPEN SWITCH     /     R2T7N    •    Standalone 2U build     /     USD",title)
    sh.set_row(0,31)
    sh.merge_range("A2:G2","Edit blue cells. Enter actual proof costs once. External breakouts excluded. Links show sampled prices, estimates still need quotes.",style("#EFF5F5"))
    sh.write_row(3,0,["Phase","Item","Qty","Unit","Extended","Basis","Fit or purchase check"],title)
    for n,(g,name,q,c,url,note) in enumerate(BOM,5):
        bg = "#F1F6F6" if n%2 else "#FFFFFF"
        reg=style(bg)
        sh.set_row(n-1,19)
        sh.write_row(n-1,0,[g,name],reg)
        sh.write(n-1,2,q,qty)
        sh.write(n-1,3,c/100,price)
        sh.write_formula(n-1,4,f"=ROUND(C{n}*D{n},2)",style(bg,fmt=cash),q*c/100)
        if url:
            sh.write_url(n-1,5,url,string="Listing")
        else:
            sh.write(n-1,5,"Estimate",style("#FFF1DA","#884800"))
        sh.write(n-1,6,note,reg)
    sh.write("A22","Tax rate",title)
    sh.write("B22",.08875,style("#E1F2FF","#005C98",False,"0.000%"))
    sh.data_validation("C5:C20",dict(validate="integer",criteria=">=",value=0))
    sh.data_validation("D5:D20",dict(validate="decimal",criteria=">=",value=0))
    sh.data_validation("B22",dict(validate="decimal",criteria="between",minimum=0,maximum=1))
    pre,add,total,left=totals()
    for i,(label,formula,value) in enumerate([
        ("Additional before tax incl. all freight","SUM(E8:E20)",add),
        ("Additional with tax","ROUND(E23*(1+B22),2)",ny(add)),
        ("Full build before tax","SUM(E5:E20)",pre),
        ("Full build with tax","ROUND(E25*(1+B22),2)",total),
        ("Room below $300 incl. tax","ROUND(299.99-E26,2)",left)],23):
        sh.merge_range(f"A{i}:D{i}",label,title)
        sh.write_formula(f"E{i}","="+formula,style("#D6F2E9",bold=True,fmt=cash),value/100)
    sh.merge_range("A29:G29","Provisional NYC tax on entire amount. Assumes owner assembly and existing shop tools. Add any purchase minimums or tooling shortfall to Other.",style("#EFF5F5"))
    book.close()


if __name__ == "__main__":
    workbook()
    print(totals())
