#!/usr/bin/env python3
"""R14D synthetic diagram-contract experiment.
No network/model calls. Uses Graphviz + pydot + CairoSVG to test whether a
student product can mechanically verify structured diagrams and fail closed on
raster-only outputs.
"""
from __future__ import annotations
import hashlib, io, json, subprocess, contextlib, platform
import xml.etree.ElementTree as ET
import pydot
from PIL import Image
import cairosvg

FIXTURES = [
    {"id":"milestones","title":"Synthetic project milestones","description":"A five-step project flow from brief to submission.","nodes":{"n1":"Brief","n2":"Research","n3":"Draft","n4":"Review","n5":"Submit"},"edges":[["n1","n2"],["n2","n3"],["n3","n4"],["n4","n5"]]},
    {"id":"analysis","title":"Synthetic data workflow","description":"A four-step data workflow from collection to visualization.","nodes":{"n1":"Collect","n2":"Clean","n3":"Analyze","n4":"Visualize"},"edges":[["n1","n2"],["n2","n3"],["n3","n4"]]},
    {"id":"citation","title":"Synthetic citation workflow","description":"A five-step evidence workflow from source to bibliography.","nodes":{"n1":"Source","n2":"Note","n3":"Draft","n4":"Citation","n5":"Bibliography"},"edges":[["n1","n2"],["n2","n3"],["n3","n4"],["n4","n5"]]},
    {"id":"feedback","title":"Synthetic feedback loop","description":"A feedback loop with a revision cycle before approval.","nodes":{"n1":"Draft","n2":"Check","n3":"Revise","n4":"Approve"},"edges":[["n1","n2"],["n2","n4"],["n2","n3"],["n3","n2"]]}
]

def q(s):
    return '"' + s.replace('\\','\\\\').replace('"','\\"') + '"'

def dot_from(spec, mutation="exact"):
    nodes=dict(spec["nodes"]); edges=[tuple(x) for x in spec["edges"]]
    if mutation=="missing_node":
        victim=sorted(nodes)[-1]; nodes.pop(victim); edges=[e for e in edges if victim not in e]
    elif mutation=="wrong_label":
        k=sorted(nodes)[1]; nodes[k]+="X"
    elif mutation=="reversed_edge":
        a,b=edges[0]; edges[0]=(b,a)
    elif mutation=="extra_edge":
        edges.append((sorted(nodes)[0],sorted(nodes)[-1]))
    lines=["digraph G {","  rankdir=LR;"]
    lines += [f"  {q(n)} [label={q(label)}];" for n,label in nodes.items()]
    lines += [f"  {q(a)} -> {q(b)};" for a,b in edges]
    if mutation=="malformed": lines.append('  "broken" -> ;')
    lines.append("}")
    return "\n".join(lines)

def parse_dot(dot_text):
    with contextlib.redirect_stdout(io.StringIO()):
        graphs=pydot.graph_from_dot_data(dot_text)
    if not graphs: raise ValueError("DOT parse failed")
    g=graphs[0]; nodes={}
    for n in g.get_nodes():
        name=n.get_name().strip('"')
        if name in {"node","graph","edge","\\n"} or not name.strip(): continue
        nodes[name]=n.get_attributes().get("label",name).strip('"')
    edges=[(e.get_source().strip('"'),e.get_destination().strip('"')) for e in g.get_edges()]
    return nodes,edges

def validate_semantics(spec,dot_text):
    try: nodes,edges=parse_dot(dot_text)
    except Exception as e: return False,f"parse_error:{type(e).__name__}"
    if nodes!=spec["nodes"]: return False,"node_or_label_mismatch"
    if set(edges)!={tuple(x) for x in spec["edges"]}: return False,"edge_mismatch"
    return True,"ok"

def render_svg(dot_text):
    p=subprocess.run(["dot","-Tsvg"],input=dot_text.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode: raise RuntimeError(p.stderr.decode(errors="replace"))
    return p.stdout

def inject_accessibility(svg_bytes,spec):
    root=ET.fromstring(svg_bytes); ns="{http://www.w3.org/2000/svg}"
    title=ET.Element(ns+"title",{"id":"r14d-title"}); title.text=spec["title"]
    desc=ET.Element(ns+"desc",{"id":"r14d-desc"}); desc.text=spec["description"]
    root.insert(0,desc); root.insert(0,title); root.set("role","img"); root.set("aria-labelledby","r14d-title r14d-desc")
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)

def validate_svg_text(spec,svg_bytes):
    root=ET.fromstring(svg_bytes)
    texts={el.text.strip() for el in root.iter() if el.tag.endswith("text") and el.text}
    return set(spec["nodes"].values()).issubset(texts)

def tamper_svg(svg_bytes,victim):
    s=svg_bytes.decode("utf-8")
    return s.replace(f">{victim}<",f">{victim}X<",1).encode()

def sha256(b): return hashlib.sha256(b).hexdigest()

results=[]
for spec in FIXTURES:
    for mutation in ["exact","missing_node","wrong_label","reversed_edge","extra_edge","malformed"]:
        dot=dot_from(spec,mutation); valid,reason=validate_semantics(spec,dot)
        r={"fixture":spec["id"],"trial":mutation,"expected_valid":mutation=="exact","gate_valid":valid,"reason":reason}
        if mutation=="exact" and valid:
            svg=inject_accessibility(render_svg(dot),spec)
            r["svg_label_check"]=validate_svg_text(spec,svg); r["svg_sha256"]=sha256(svg)
            png=cairosvg.svg2png(bytestring=svg); im=Image.open(io.BytesIO(png))
            r["png_mode"]=im.mode; r["png_size"]=list(im.size)
            r["png_text_metadata_keys"]=sorted(k for k in im.info if "text" in k.lower() or k.lower() in {"comment","description","title"})
            r["png_verdict"]="unverified_raster" if not r["png_text_metadata_keys"] else "metadata_present"
            victim=next(iter(spec["nodes"].values()))
            r["tampered_svg_label_check"]=validate_svg_text(spec,tamper_svg(svg,victim))
        results.append(r)

environment={"python":platform.python_version(),"graphviz":subprocess.run(["dot","-V"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True).stderr.strip(),"pydot":getattr(pydot,"__version__","unknown"),"cairosvg":getattr(cairosvg,"__version__","unknown")}
summary={
    "fixtures":len(FIXTURES),
    "source_trials":len(results),
    "valid_exact_passed":sum(r["trial"]=="exact" and r["gate_valid"] for r in results),
    "invalid_mutations_rejected":sum(r["trial"]!="exact" and not r["gate_valid"] for r in results),
    "invalid_mutations_total":sum(r["trial"]!="exact" for r in results),
    "rendered_svg_label_checks_passed":sum(r.get("svg_label_check") is True for r in results),
    "tampered_svg_rejected":sum(r.get("tampered_svg_label_check") is False for r in results),
    "raster_outputs_fail_closed_unverified":sum(r.get("png_verdict")=="unverified_raster" for r in results)
}
print(json.dumps({"environment":environment,"summary":summary,"results":results},indent=2))
