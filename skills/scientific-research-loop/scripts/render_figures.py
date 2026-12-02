"""Render auditable scientific figures from versionable JSON, CSV and image files."""
import argparse
import csv
import hashlib
import json
import math
import shutil
import uuid
from pathlib import Path
from figure_audit import (audit_rows, check_palette, check_shared_scales, checked, color_style, digest,
                          source_file, validate_uncertainty, verify, write_panel_data)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image
except ModuleNotFoundError as exc:
    raise SystemExit("Install the figure dependencies from scripts/figure-requirements.txt.") from exc


PALETTE = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#252525")
MARKERS = ("o", "s", "^", "D", "v", "P")
LINES = ("-", "--", "-.", ":")
FORMATS = ("pdf", "svg", "png", "tiff")
CHARTS = ("line", "scatter", "paired", "histogram", "ecdf", "box", "violin", "bar", "interval",
          "heatmap", "image", "diagram")


def numbers(rows, field):
    return [checked(row[field], field) for row in rows]


def read_rows(path, panel):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        csv_input = csv.DictReader(handle)
        fields = csv_input.fieldnames or []
        if len(set(fields)) != len(fields):
            raise ValueError(f"Duplicate fields in {path.name}")
        rows = list(csv_input)
    predicates = panel.get("where", {})
    if not all(key in fields for key in predicates):
        raise ValueError(f"Unknown filter column in {path.name}")
    selected = [(i, r) for i, r in enumerate(rows, 1) if
                all(r[key] in (value if isinstance(value, list) else [value]) for key,value in predicates.items())]
    if not selected:
        raise ValueError(f"No matching observations in {path.name}")
    if any(None in row or None in row.values() for _, row in selected):
        raise ValueError(f"Malformed CSV row in {path.name}")
    return selected, len(rows)


def groups(rows, panel):
    field = panel.get("group")
    if field is None:
        return [(panel.get("series", ""), rows)]
    split = {}
    for row in rows:
        split.setdefault(row[field], []).append(row)
    order = panel.get("order", list(split))
    if len(order) != len(split) or set(order) != set(split):
        raise ValueError("Group order must contain each selected group exactly once.")
    return [(name, split[name]) for name in order]


def bounds(ax,panel):
    for axis in ("x","y"):
        get = panel.get(axis+"lim")
        if get is not None:
            low, high = [checked(v, axis+"lim") for v in get]
            if low >= high:
                raise ValueError(f"{axis} limits must be increasing.")
            getattr(ax, "set_"+axis+"lim")(low,high)
    for key, fn in (("reference_x", ax.axvline), ("reference_y", ax.axhline)):
        if key in panel:
            fn(checked(panel[key],key),color="#6b7280",linestyle="--",linewidth=.8,zorder=0)


def color_options(panel):
    palette, center = color_style(panel)
    if center is not None:
        return {"cmap":palette,"norm":TwoSlopeNorm(vcenter=center,
                                                   vmin=panel["vmin"],vmax=panel["vmax"])}
    return {"cmap":palette,"vmin":panel.get("vmin"),"vmax":panel.get("vmax")}


def plot_data(ax, panel, rows):
    kind=panel["kind"]
    display=panel.get("category_labels",{})
    derived={}
    if kind=="interval":
        labels=[r[panel["label"]] for r in rows]
        if len(set(labels)) != len(labels):
            raise ValueError("Intervals require a unique label for each row.")
        x, low, high=(np.array(numbers(rows,panel[k])) for k in ("y","low","high"))
        if np.any((low>x) | (x>high)):
            raise ValueError("An interval does not contain its estimate.")
        locations=np.arange(len(x))
        ax.errorbar(x,locations,xerr=[x-low,high-x],fmt="o",color=PALETTE[0],capsize=3,markersize=4)
        ax.set_yticks(locations,[display.get(label,label) for label in labels])
        ax.invert_yaxis()
        ax.grid(axis="x",alpha=.22)
    elif kind=="heatmap":
        columns, row_labels=panel["columns"], [r[panel["label"]] for r in rows]
        if len(columns)!=len(set(columns)) or len(row_labels)!=len(set(row_labels)):
            raise ValueError("Heatmap row labels and columns must be unique.")
        matrix=np.array([numbers(rows,key) for key in columns]).T
        canvas=ax.imshow(matrix,aspect="auto",**color_options(panel))
        derived["color_limits"]=list(canvas.get_clim())
        ax.set_xticks(range(len(columns)),panel.get("column_labels",columns))
        ax.set_yticks(range(len(row_labels)),[display.get(label,label) for label in row_labels])
        ax.figure.colorbar(canvas,ax=ax,shrink=.86,label=panel["color_label"])
    elif kind in ("box","violin"):
        series=groups(rows,panel)
        values=[numbers(group,panel["y"]) for _,group in series]
        positions=np.arange(1,len(series)+1)
        if kind=="violin":
            if any(len(v)<2 or min(v)==max(v) for v in values):
                raise ValueError("Violin needs at least two distinct observations per group.")
            pieces=ax.violinplot(values,positions=positions,showmedians=True)
            for body in pieces["bodies"]:
                body.set_facecolor(PALETTE[0])
        else:
            ax.boxplot(values,positions=positions,widths=.52,showfliers=not panel.get("points",True),
                       medianprops={"color":PALETTE[1],"linewidth":1.3})
        if panel.get("points",True):
            random=np.random.default_rng(1987)
            for pos,val in zip(positions,values):
                ax.scatter(pos+random.uniform(-.17,.17,len(val)),val,s=8,color=PALETTE[0],alpha=.32,zorder=3)
        ax.set_xticks(positions,[display.get(label,label) for label,_ in series])
    elif kind=="bar":
        labels=[r[panel["label"]] for r in rows]
        values=numbers(rows,panel["y"])
        if len(labels)!=len(set(labels)):
            raise ValueError("Bar categories must be unique.")
        if "ylim" in panel and not panel["ylim"][0]<=0<=panel["ylim"][1]:
            raise ValueError("A bar chart must show its zero baseline.")
        ax.bar(range(len(labels)),values,color=PALETTE[0],width=.62)
        ax.set_xticks(range(len(labels)),[display.get(label,label) for label in labels])
    elif kind=="paired":
        ids=[row[panel["id"]] for row in rows]
        if len(set(ids))!=len(ids):
            raise ValueError("A paired plot needs one row per independent unit.")
        left,right=(numbers(rows,panel[k]) for k in ("left","right"))
        for before,after in zip(left,right):
            ax.plot((0,1),(before,after),marker="o",markersize=2.3,linewidth=.75,color=PALETTE[0],alpha=.29)
        ax.set_xticks((0,1),panel["labels"])
    else:
        series=groups(rows,panel)
        if kind=="histogram":
            all_values=numbers(rows,panel["y"])
            bins=np.histogram_bin_edges(all_values,bins=panel.get("bins","auto"))
            derived={"edges":bins.tolist(),"density":panel.get("density",False),"bin_heights":{}}
        for idx,(label,group) in enumerate(series):
            color=PALETTE[idx%len(PALETTE)]
            y=numbers(group,panel["y"])
            if kind=="histogram":
                counts, _edges, _artists=ax.hist(y,bins=bins,histtype="step",linewidth=1.3,color=color,label=label,
                                                linestyle=LINES[idx%len(LINES)],density=panel.get("density",False))
                if not np.isfinite(counts).all():
                    raise ValueError("Histogram density is undefined for a group without values in the supplied bins.")
                derived["bin_heights"][label]=counts.tolist()
                continue
            if kind=="ecdf":
                observed, counts=np.unique(y,return_counts=True)
                fractions=np.cumsum(counts)/len(y)
                left,right=panel.get("xlim",(observed[0],observed[-1]))
                ax.step(np.r_[min(left,observed[0]),observed,max(right,observed[-1])],
                        np.r_[0,fractions,1],where="post",label=label,
                        linewidth=1.3,color=color,linestyle=LINES[idx%len(LINES)])
                ax.set_ylim(0,1.03)
                derived[label]={"x":observed.tolist(),"fraction":fractions.tolist()}
                continue
            x=numbers(group,panel["x"])
            marker=MARKERS[idx%len(MARKERS)]
            if kind=="scatter":
                ax.scatter(x,y,label=label,color=color,marker=marker,s=18,alpha=.62)
                continue
            if any(a>=b for a,b in zip(x,x[1:])):
                raise ValueError("Line x must be strictly increasing within each series.")
            ax.plot(x,y,label=label,color=color,linestyle=LINES[idx%len(LINES)],linewidth=1.3,
                    drawstyle="steps-post" if panel.get("step") else "default",
                    marker=marker if panel.get("markers",False) else None,markersize=3)
            if "low" in panel or "high" in panel:
                low,high=(numbers(group,panel[k]) for k in ("low","high"))
                if any(not a<=b<=c for a,b,c in zip(low,y,high)):
                    raise ValueError("A band does not contain its estimate.")
                ax.fill_between(x,low,high,color=color,alpha=.19,linewidth=0,
                                step="post" if panel.get("step") else None)
        if len(series)>1:
            ax.legend(frameon=False,loc=panel.get("legend","best"))
    ax.set(xlabel=panel.get("xlabel",""),ylabel=panel.get("ylabel",""))
    bounds(ax,panel)
    return derived


def plot_diagram(ax, panel):
    if not panel["nodes"] or not panel.get("caption"):
        raise ValueError("Provide diagram nodes and a caption identifying it as a schematic.")
    nodes={}
    for node in panel["nodes"]:
        x,y,w,h=(checked(node[k],k) for k in ("x","y","w","h"))
        if not (0<=x<x+w<=1 and 0<=y<y+h<=1) or node["id"] in nodes:
            raise ValueError("Diagram boxes must have unique IDs and fit normalized panel bounds.")
        nodes[node["id"]]=(x,y,w,h)
        box=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008",facecolor="#eaf4fa",
                            linewidth=1.1,edgecolor="#155c84",transform=ax.transAxes)
        ax.add_patch(box)
        ax.text(x+w/2,y+h/2,node["label"],ha="center",va="center",transform=ax.transAxes)
    anchors={"left":(0,.5),"right":(1,.5),"top":(.5,1),"bottom":(.5,0)}
    for edge in panel["edges"]:
        ends=[]
        for key in ("from","to"):
            x,y,w,h=nodes[edge[key]]
            fx,fy=anchors[edge[key+"_side"]]
            ends.append((x+w*fx,y+h*fy))
        ax.annotate("",xy=ends[1],xytext=ends[0],xycoords="axes fraction",
                    arrowprops={"arrowstyle":"->","color":"#4b5563","linewidth":1.15,
                                "connectionstyle": f"arc3,rad={checked(edge.get('arc',0),'arc')}"})
        if edge.get("label"):
            x,y=edge["label_at"]
            ax.text(x,y,edge["label"],ha="center",va="center",transform=ax.transAxes,fontsize=7,
                    bbox={"facecolor":"white","edgecolor":"none","pad":1})
    ax.set_axis_off()


def plot_image(ax, panel, path, publication):
    for field in ("provenance","processing","caption"):
        if not isinstance(panel.get(field),str) or not panel[field].strip():
            raise ValueError(f"Image panel requires a documented {field}.")
    if panel.get("image_status") not in ("observed","simulation","illustration","third_party"):
        raise ValueError("Declare image_status as observed, simulation, illustration or third_party.")
    if panel["image_status"]=="third_party" and not panel.get("rights"):
        raise ValueError("Record third-party image rights.")
    with Image.open(path) as raw:
        if getattr(raw,"n_frames",1) != 1:
            raise ValueError("Prepare a documented projection or frame before importing a multi-frame image.")
        if raw.mode == "P":
            raw = raw.convert("RGBA")
        if raw.mode not in ("1","L","RGB","RGBA","I","F","I;16","I;16L","I;16B"):
            raise ValueError("Convert unsupported color modes to a documented grayscale, RGB or RGBA file.")
        pixels=np.array(raw)
    if pixels.ndim!=2 and any(k in panel for k in ("vmin","vmax","color_center","color_group")):
        raise ValueError("Intensity limits apply to grayscale numeric images only.")
    canvas=ax.imshow(pixels,interpolation="nearest",**color_options(panel))
    if "scale_bar" in panel:
        scale=panel["scale_bar"]
        if panel["image_status"] not in ("observed","third_party") or not scale.get("calibration"):
            raise ValueError("A scale bar requires an observed source and documented calibration.")
        height,width=pixels.shape[:2]
        pitch=checked(scale["units_per_pixel"],"units_per_pixel")
        distance=checked(scale["length"],"scale bar length")
        if pitch<=0 or distance<=0 or distance/pitch>width*.8:
            raise ValueError("The scale bar must have positive calibration and fit inside the image.")
        end,start_y=width*.92,height*.9
        start=end-distance/pitch
        ax.plot([start,end],[start_y,start_y],color="black",linewidth=3.3)
        ax.plot([start,end],[start_y,start_y],color="white",linewidth=1.8)
        ax.text((start+end)/2,start_y-height*.035,f"{distance:g} {scale['unit']}",
                ha="center",va="bottom",color="white",
                bbox={"facecolor":"black","edgecolor":"none","pad":1.1})
    ax.set_axis_off()
    def pixel_hash(matrix):
        encoded=hashlib.sha256(f"{matrix.shape}:{matrix.dtype}:".encode())
        encoded.update(matrix.tobytes(order="C"))
        return encoded.hexdigest()

    exact=pixel_hash(pixels)
    symmetries=[exact]
    for quarter_turn in range(4):
        view=np.rot90(pixels,quarter_turn,axes=(0,1))
        if quarter_turn:
            symmetries.append(pixel_hash(view))
        symmetries.append(pixel_hash(np.flip(view,axis=1)))
    height,width=pixels.shape[:2]
    record={"pixels_sha256":exact,"rotations_and_reflections_sha256":min(symmetries),
            "source_pixels":[width,height]}
    if pixels.ndim==2:
        lo,hi=canvas.get_clim()
        clipped=int(np.count_nonzero((pixels<lo) | (pixels>hi)))
        if clipped and publication and not str(panel.get("clipping_reason","")).strip():
            raise ValueError(f"Intensity limits saturate {clipped} pixels. Give clipping_reason or expand the display.")
        record.update(color_limits=[lo,hi],saturated_pixels=clipped)
    return record


def render(recipe, destination):
    recipe=recipe.resolve()
    base=recipe.parent
    plan=json.loads(recipe.read_text(encoding="utf-8"))
    caption=plan["caption"]
    panels=plan["panels"]
    publication=plan.get("audit_profile")=="publication"
    ncols=plan.get("ncols",1)
    dpi=plan.get("dpi",300)
    if not panels or not caption.strip() or not 1<=ncols<=len(panels):
        raise ValueError("Provide a figure caption, panels and a valid column count.")
    if not 72<=dpi<=1200:
        raise ValueError("DPI must be between 72 and 1200.")
    width,height=[checked(v,"size_mm")/25.4 for v in plan.get("size_mm",[178,115])]
    if width<=0 or height<=0 or width*dpi*height*dpi>80_000_000:
        raise ValueError("Figure dimensions are invalid or exceed the raster pixel budget.")
    formats=plan.get("formats",list(FORMATS))
    if not formats or len(formats)!=len(set(formats)) or set(formats)-set(FORMATS):
        raise ValueError("Use any combination of pdf, svg, png and tiff.")
    check_shared_scales(panels)
    plt.rcParams.update({"font.size":8.5,"axes.titlesize":9.5,"axes.labelsize":8.5,
                         "xtick.labelsize":7.5,"ytick.labelsize":7.5,"legend.fontsize":7.5,
                         "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,
                         "svg.fonttype":"none","axes.unicode_minus":True})
    destination=destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Use a new output directory: {destination}")
    destination.parent.mkdir(parents=True,exist_ok=True)
    nrows=math.ceil(len(panels)/ncols)
    fig, axes=plt.subplots(nrows,ncols,figsize=(width,height),layout="constrained",squeeze=False)
    fig.get_layout_engine().set(w_pad=.065,h_pad=.07)
    panel_records=[]
    data_exports=[]
    rendered_images=[]
    image_hashes={}
    try:
        for idx,(ax,panel) in enumerate(zip(axes.flat,panels)):
            kind=panel["kind"]
            if kind not in CHARTS:
                raise ValueError(f"Chart type unsupported: {kind}")
            letter=chr(ord("A")+idx) if idx<26 else str(idx+1)
            record={"panel":letter,"kind":kind,"spec":panel}
            check_palette(panel,publication)
            validate_uncertainty(panel,publication)
            if kind=="diagram":
                plot_diagram(ax,panel)
                record["evidence"]="schematic"
            else:
                path=source_file(base,panel["source"])
                record.update(source=panel["source"],sha256=digest(path))
                if "source_sha256" in panel and record["sha256"]!=panel["source_sha256"]:
                    raise ValueError(f"Panel {letter}: input differs from registered source_sha256.")
                if kind=="image":
                    record.update(plot_image(ax,panel,path,publication))
                    record["evidence"]=panel["image_status"]
                    orientation=record["rotations_and_reflections_sha256"]
                    same=image_hashes.get(orientation)
                    if same is not None:
                        prior, prior_pixels=same
                        exact=prior_pixels==record["pixels_sha256"]
                        match="identical decoded pixels" if exact else "identical pixels after a rotation or reflection"
                        if publication and not str(panel.get("reuse_reason", "")).strip():
                            raise ValueError(f"Panels {prior} and {letter} have {match}. Document intentional reuse.")
                        label="identical_pixels_to_panel" if exact else "rotated_or_reflected_pixels_to_panel"
                        record[label]=prior
                    else:
                        image_hashes[orientation]=(letter,record["pixels_sha256"])
                    rendered_images.append((ax,panel,record))
                else:
                    if not panel.get("provenance") or not panel.get("unit_of_analysis"):
                        raise ValueError("Data panels require provenance and the unit of analysis.")
                    indexed,total=read_rows(path,panel)
                    rows=[row for _,row in indexed]
                    if "expected_n" in panel and panel["expected_n"]!=len(rows):
                        raise ValueError(f"Panel {letter}: expected {panel['expected_n']} rows, found {len(rows)}.")
                    audit, columns=audit_rows(panel,indexed,publication)
                    rendered=plot_data(ax,panel,rows)
                    record.update(evidence="data",data_rows=len(rows),source_rows=total,
                                  row_numbers=[i for i,_ in indexed])
                    record.update(audit)
                    record["axis_limits"]={"x":list(ax.get_xlim()),"y":list(ax.get_ylim())}
                    if rendered:
                        record["computed_coordinates"]=rendered
                    if plan.get("export_panel_data"):
                        data_exports.append((record,indexed,columns))
            title=panel.get("title","")
            if len(panels)>1:
                title=f"{letter}   {title}"
            if title:
                ax.set_title(title,loc="left",fontweight="semibold",pad=6)
            panel_records.append(record)
        for ax in list(axes.flat)[len(panels):]:
            ax.set_visible(False)
        fig.set_facecolor("white")
        if rendered_images:
            fig.canvas.draw()
        for ax,panel,record in rendered_images:
            bbox=ax.get_window_extent()
            shape=record["source_pixels"]
            effective=min(shape[0]*fig.dpi/bbox.width,shape[1]*fig.dpi/bbox.height)
            record["effective_source_dpi"]=round(effective,1)
            if "min_effective_dpi" in panel:
                required=checked(panel["min_effective_dpi"],"min_effective_dpi")
                raster_dpi=min(effective,dpi) if {"png","tiff"}.intersection(formats) else effective
                if required<=0 or raster_dpi<required:
                    raise ValueError(f"Panel {record['panel']}: effective raster resolution {raster_dpi:.1f} DPI below {required:g}.")
        target=destination.parent / f".figure-{uuid.uuid4().hex}"
        target.mkdir()
        try:
            for record,indexed,columns in data_exports:
                record["data_file"]=write_panel_data(target,record["panel"],indexed,columns)
            for fmt in formats:
                kwargs={"pil_kwargs":{"compression":"tiff_lzw"}} if fmt=="tiff" else {}
                fig.savefig(target/f"figure.{fmt}",dpi=dpi,facecolor="white",**kwargs)
            notes=[caption]
            notes.extend(f"**{r['panel']}.** {p['caption']}" for r,p in zip(panel_records,panels) if p.get("caption"))
            (target/"caption.md").write_text("\n\n".join(notes)+"\n",encoding="utf-8")
            if plan.get("alt_text"):
                (target/"alt-text.txt").write_text(plan["alt_text"].strip()+"\n",encoding="utf-8")
            (target/"recipe.json").write_bytes(recipe.read_bytes())
            manifest={"schema":2,"audit_profile":plan.get("audit_profile","standard"),
                      "matplotlib":matplotlib.__version__,"numpy":np.__version__,
                      "recipe_sha256":digest(recipe),"size_mm":plan.get("size_mm",[178,115]),
                      "dpi":dpi,"panels":panel_records,
                      "files":{file.name:digest(file) for file in sorted(target.iterdir())}}
            (target/"figure-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            target.rename(destination)
        finally:
            if target.exists():
                shutil.rmtree(target)
    finally:
        plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--recipe",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--verify",action="store_true",help="Verify recipe, panel sources and exported artifacts.")
    args=p.parse_args()
    try:
        if args.verify:
            print(f"Verified {verify(args.recipe,args.out)} panel(s).")
        else:
            render(args.recipe,args.out)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.exit(2,f"Cannot render figure: {exc}\n")


if __name__=="__main__":
    main()
