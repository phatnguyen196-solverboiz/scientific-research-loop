"""Create matching Markdown and standalone LaTeX from one manuscript and bound numbers."""
import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from .evidence import TOKEN, resolve
from .ledger import Ledger, StudyError, read

CITATION = re.compile(r"\[@([a-z][a-z0-9_-]*)\]")
TEX_CHARS = {"\\":r"\textbackslash{}", "&":r"\&", "%":r"\%", "$":r"\$",
             "#":r"\#", "_":r"\_", "{":r"\{", "}":r"\}", "~":r"\textasciitilde{}", "^":r"\textasciicircum{}"}


def escape(value):
    return "".join(TEX_CHARS.get(c,c) for c in value)


def export(article, ledger, dest, pdf=False, extra=None):
    decision = read(ledger.out/"decision.json")
    ledger.check_protocol()
    if ledger.final.exists():
        ledger.verified_confirmation()
        if decision["outcome"] != read(ledger.final)["outcome"]:
            raise StudyError("Editorial verdict conflicts with frozen confirmation.")
    elif decision["outcome"] != "inconclusive":
        raise StudyError("A positive verdict has no confirmation.")
    if article["outcome"] != decision["outcome"]:
        raise StudyError("The manuscript targets a different scientific outcome.")
    catalog, claim_map = read(ledger.study/"claims.json"), {}
    references = article.get("references",{})
    extra = extra or {}
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)

    def text_with_proof(text, location):
        def swap(match):
            name=match.group(1)
            if name not in catalog and name not in extra:
                raise StudyError(f"Undefined claim {name} in {location}.")
            if name not in claim_map:
                if name in extra:
                    entry=dict(extra[name])
                    digits=entry.pop("digits",0)
                else:
                    entry=resolve(ledger,catalog[name])
                    digits=catalog[name].get("digits",3)
                entry["display"]=f"{entry['value']:.{digits}f}"
                entry["locations"]=[]
                claim_map[name]=entry
            entry=claim_map[name]
            if location not in entry["locations"]:
                entry["locations"].append(location)
            return entry["display"]
        value=TOKEN.sub(swap,text)
        if "[[" in value or "]]" in value:
            raise StudyError("Malformed quantitative claim.")
        for key in CITATION.findall(value):
            if key not in references:
                raise StudyError(f"Missing bibliography entry: {key}")
        return value

    def tex_text(value):
        return CITATION.sub(lambda m:r"\cite{"+m.group(1)+"}", escape(value))

    def md_text(value):
        return CITATION.sub(lambda m:"["+str(list(references).index(m.group(1))+1)+"]",value)

    title=article["title"]
    tex=[r"\documentclass[11pt,a4paper]{article}",r"\usepackage[margin=24mm,top=21mm,bottom=20mm]{geometry}",
         r"\usepackage{booktabs,xcolor,hyperref}",r"\definecolor{plotink}{RGB}{20,97,100}",
         r"\hypersetup{colorlinks=true,urlcolor=plotink,citecolor=plotink,linkcolor=black}",
         r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt plus 1pt}\raggedbottom",
         r"\begin{document}",r"{\LARGE\bfseries "+escape(title)+r"\par}\vspace{4pt}",
         r"{\small "+escape(article["byline"])+r"\par}\medskip"]
    md=["# "+title,article["byline"]]
    section="Abstract"
    for block in article["blocks"]:
        kind=block["kind"]
        if kind=="break":
            tex.append(r"\newpage")
            continue
        if kind=="heading":
            section=block["text"]
            tex.append(r"\section*{"+escape(section)+"}")
            md.append("## "+section)
        elif kind in ("p","result"):
            raw=block["text"]
            if kind=="result" and re.search(r"\d",CITATION.sub("",TOKEN.sub("",raw))):
                raise StudyError(f"Literal quantitative result in {section}. Register it in the claim catalog.")
            content=text_with_proof(raw,section)
            md.append(md_text(content))
            tex.append(tex_text(content)+r"\par")
        elif kind=="table":
            caption=block["caption"]
            cells=[[text_with_proof(t,caption) for t in row] for row in block["rows"]]
            columns=block["columns"]
            if any(len(row)!=len(columns) for row in cells):
                raise StudyError("Table dimensions disagree.")
            tex.extend([r"\par\smallskip{\small\bfseries "+escape(caption)+r"\par}",r"\begin{center}\small",
                        r"\begin{tabular}{@{}l"+"r"*(len(columns)-1)+r"@{}}\toprule",
                        " & ".join(map(escape,columns))+r"\\ \midrule"])
            tex.extend(" & ".join(map(escape,row))+r"\\" for row in cells)
            tex.extend([r"\bottomrule\end{tabular}\end{center}"])
            md.append("**"+caption+"**\n\n"+"| "+" | ".join(columns)+" |\n|"+("|".join("---" for _ in columns))+
                      "|\n"+"\n".join("| "+" | ".join(row)+" |" for row in cells))
        elif kind=="interval_plot":
            rows=[[row[0],*[float(text_with_proof(x,"Figure 1")) for x in row[1:]]] for row in block["rows"]]
            figure,svg=interval_figure(rows)
            tex.extend([r"\begin{center}",figure,r"\end{center}",
                        r"{\small\textbf{Figure 1.} "+escape(block["caption"])+r"\par}"])
            (dest/"effect-intervals.svg").write_text(svg,encoding="utf-8")
            md.append("![Paired decreases in mean absolute error](effect-intervals.svg)\n\n"+block["caption"])
        else:
            raise StudyError(f"Unsupported manuscript block: {kind}")
    if references:
        tex.append(r"\begin{thebibliography}{99}\small")
        md.append("## References")
        for i,(key,ref) in enumerate(references.items(),1):
            if not ref["url"].startswith("https://") or "{" in ref["url"] or "}" in ref["url"]:
                raise StudyError("Invalid reference URL.")
            tex.append(r"\bibitem{"+key+"} "+escape(ref["text"])+r" \href{"+ref["url"]+"}{"+escape(ref["label"])+r"}.")
            md.append(f"{i}. {ref['text']} [{ref['label']}]({ref['url']}).")
        tex.append(r"\end{thebibliography}")
    tex.append(r"\end{document}")
    source=dest/"manuscript.tex"
    source.write_text("\n".join(tex)+"\n",encoding="utf-8",newline="\n")
    (dest/"manuscript.md").write_text("\n\n".join(md)+"\n",encoding="utf-8",newline="\n")
    (dest/"claim-map.json").write_text(json.dumps(claim_map,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if pdf:
        compile_pdf(source)
    return claim_map


def interval_figure(rows):
    left,right=95,399
    lo=min(-0.006,min(r[2] for r in rows))
    hi=max(0.09,max(r[3] for r in rows))
    def x(value):
        return left+(value-lo)*(right-left)/(hi-lo)
    top=19*len(rows)+22
    parts=[r"\setlength{\unitlength}{1pt}",rf"\begin{{picture}}(415,{top})"]
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{top*1.45:.0f}" viewBox="0 0 415 {top}">',
         '<rect width="415" height="100%" fill="white"/>']
    def line(a,b,c,d,color="black",width=0.7):
        if b == d:
            x0, y0 = min(a,c), b-width/2
            w, h = max(abs(c-a),0.01), width
        elif a == c:
            x0, y0 = a-width/2, min(b,d)
            w, h = width, max(abs(d-b),0.01)
        else:
            raise StudyError("Expected a horizontal or vertical plot line.")
        parts.append(rf"\put({x0:.2f},{y0:.2f}){{\color{{{color}}}\rule{{{w:.2f}pt}}{{{h:.2f}pt}}}}")
        ink="#146164" if color=="plotink" else "#595959"
        svg.append(f'<path d="M {a:.2f} {top-b:.2f} L {c:.2f} {top-d:.2f}" stroke="{ink}" stroke-width="{width}"/>')
    def label(px,py,value):
        parts.append(rf"\put({px:.1f},{py:.1f}){{\makebox(0,0)[l]{{\scriptsize {escape(value)}}}}}")
        svg.append(f'<text x="{px:.1f}" y="{top-py+3:.1f}" font-family="sans-serif" font-size="8">{html.escape(value)}</text>')
    line(left,13,right,13)
    for tick in (0,0.02,0.04,0.06,0.08):
        line(x(tick),11,x(tick),15)
        label(x(tick)-6,4,f"{tick:.2f}")
    line(x(0),15,x(0),top-2)
    for i,(name,mean,low,high) in enumerate(rows):
        y=top-9-i*19
        if not low<=mean<=high:
            raise StudyError("Interval does not contain the displayed estimate.")
        label(0,y,name)
        line(x(low),y,x(high),y,"plotink",1.8)
        for val in (low,high):
            line(x(val),y-3,x(val),y+3,"plotink",1.2)
        parts.append(rf"\put({x(mean):.2f},{y:.2f}){{\color{{plotink}}\circle*{{4}}}}")
        svg.append(f'<circle cx="{x(mean):.2f}" cy="{top-y:.2f}" r="2" fill="#146164"/>')
    return "\n".join(parts+[r"\end{picture}"]),"\n".join(svg+["</svg>"])


def compile_pdf(source):
    tectonic=shutil.which("tectonic")
    xelatex=shutil.which("xelatex")
    if not tectonic and not xelatex:
        raise StudyError("Install Tectonic or XeLaTeX to compile manuscript.tex.")
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/source.name
        shutil.copy2(source,target)
        if tectonic:
            subprocess.run([tectonic,"-X","compile",target.name],cwd=tmp,check=True)
        else:
            for _ in range(2):
                subprocess.run([xelatex,"-halt-on-error","-interaction=nonstopmode",target.name],cwd=tmp,check=True)
        shutil.copy2(target.with_suffix(".pdf"),source.with_suffix(".pdf"))


def main():
    p=argparse.ArgumentParser(description="Compile a verified structured manuscript.")
    for name in ("study","run","article","destination"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--pdf",action="store_true")
    args=p.parse_args()
    export(read(args.article),Ledger(args.study,args.run),args.destination,args.pdf)
