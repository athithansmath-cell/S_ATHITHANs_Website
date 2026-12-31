"""Build CV.pdf from data.js (and auto.js). Run: pip install reportlab && python3 build_pdf.py"""
import argparse, json, pathlib, re
from xml.sax.saxutils import escape, quoteattr
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = pathlib.Path(__file__).parent
TEAL = colors.HexColor("#0b6e75")


def load(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    return json.loads(text[text.index("=") + 1:].strip().rstrip(";"))


def style(name, **kw):
    base = dict(fontName="Helvetica", fontSize=10.5, leading=14, spaceAfter=3)
    base.update(kw)
    return ParagraphStyle(name, **base)


BODY = style("body")
NAME = style("name", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=TEAL)
H2 = style("h2", fontName="Helvetica-Bold", fontSize=13.5, leading=17, textColor=TEAL, spaceBefore=12, keepWithNext=1)
H3 = style("h3", fontName="Helvetica-Bold", spaceBefore=6, keepWithNext=1)
BULLET = style("bullet", leftIndent=12, bulletIndent=2)
ROW = style("row", leftIndent=78, firstLineIndent=0, bulletIndent=0)


def linked(text, url):
    if re.match(r"https?://", url or ""):
        return f'<link href={quoteattr(url)} color="#0b6e75">{escape(text)}</link>'
    return escape(text)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--private", help="JSON file with phone and extra sections, for a personal copy")
    ap.add_argument("--out", default=str(ROOT / "CV.pdf"))
    args = ap.parse_args()
    d = load("data.js")
    sections = d["sections"]
    seen = norm(json.dumps(sections))
    extra = [[str(a["year"]), a["title"] + (", " + a["venue"] if a["venue"] else ""),
              "https://doi.org/" + a["doi"] if a["doi"] else ""]
             for a in load("auto.js")
             if not (a["doi"] and norm(a["doi"]) in seen) and norm(a["title"]) not in seen]
    for s in sections:
        if s["id"] == "publications" and extra:
            s["groups"].insert(0, {"heading": "Recently added from ORCID", "rows": extra})

    head = [Paragraph(escape(d["name"]), NAME), Paragraph(escape(d["role"]), H3),
            Paragraph(escape(d["affiliation"]), BODY), Paragraph("Email: " + escape(", ".join(d["emails"])), BODY)]
    if args.private:
        private = json.loads(pathlib.Path(args.private).read_text(encoding="utf-8"))
        head.append(Paragraph("Phone: " + escape(private["phone"]), BODY))
        sections = sections + private["sections"]
    head.append(Paragraph(" | ".join(linked(*l) for l in d["links"]), BODY))
    photo = ROOT / d["photo"] if d.get("photo") else None
    if photo and photo.is_file():
        img = Image(str(photo), width=32 * mm, height=38 * mm, kind="proportional")
        story = [Table([[head, img]], colWidths=[138 * mm, 36 * mm],
                       style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))]
    else:
        story = head
    story.append(Spacer(1, 4))

    for s in sections:
        story.append(Paragraph(escape(s["title"]), H2))
        for g in s["groups"]:
            if g["heading"]:
                story.append(Paragraph(escape(g["heading"]), H3))
            for when, text, *url in g.get("rows", []):
                # a date column that still lets long entries split across pages
                u = url[0] if url else ""
                body = linked(text, u) if len(text) < 90 or not u else escape(text) + " " + linked("[link]", u)
                story.append(Paragraph(body, ROW if when else BULLET,
                                       bulletText=when or "\u2022"))
            for item in g.get("items", []):
                story.append(Paragraph(escape(item), BULLET, bulletText="\u2022"))

    def footer(canvas, doc):
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(colors.grey)
        canvas.drawString(18 * mm, 10 * mm, "Curriculum Vitae of " + d["name"])
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")

    SimpleDocTemplate(args.out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                      bottomMargin=18 * mm, title="Curriculum Vitae - " + d["name"], author=d["name"]
                      ).build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()
