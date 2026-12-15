"""Professional-work helpers: stdlib-first, honest fallbacks.

Runnable parts of the skills registry (skills/README.md): workbook /
document / deck generation in editable OOXML formats, descriptive
statistics, finance math, pipeline forecast, risk score, schedule
conflicts, code-review scan, readability. Judgment stays in the
playbooks; these are bookkeeping and file generation only.

XLSX rule: files written directly (openpyxl or this module) can carry
inline strings / empty cached formula values that break some editors.
Pass delivered workbooks through LibreOffice headless
(`soffice --headless --calc --convert-to xlsx`) and verify formula
count and key values afterwards. `libreoffice_pass()` does that when
soffice is available and reports honestly when it is not.
"""
import csv, io, math, os, re, shutil, statistics, subprocess, zipfile
from xml.sax.saxutils import escape

# ---------- statistics / data science ----------
def _num(v,name="value"):
    """Finite non-bool number or raise: NaN/inf/bool/string inputs are
    unmeasured, never a claimed statistic, forecast or score."""
    if isinstance(v,bool) or not isinstance(v,(int,float)):
        raise ValueError(f"{name} must be a finite number, got {type(v).__name__}")
    x=float(v)
    if not math.isfinite(x): raise ValueError(f"{name} must be finite, got {v!r}")
    return x

def _series(values,name="values"):
    if isinstance(values,(str,bytes,dict)) or values is None:
        raise ValueError(f"{name} must be a collection of numbers")
    return [_num(v,name) for v in values if v is not None and v!=""]

def _pairs(xs,ys):
    if isinstance(xs,(str,bytes,dict)) or isinstance(ys,(str,bytes,dict)) or xs is None or ys is None:
        raise ValueError("xs/ys must be collections of numbers")
    xs,ys=list(xs),list(ys)
    if len(xs)!=len(ys): raise ValueError("xs and ys must have equal length")
    return [(_num(x,"x"),_num(y,"y")) for x,y in zip(xs,ys)
            if x not in (None,"") and y not in (None,"")]

def describe(values):
    xs=_series(values)
    if not xs: return {"n":0}
    xs.sort()
    q=lambda p: xs[min(len(xs)-1,int(p*len(xs)))]
    return {"n":len(xs),"mean":statistics.fmean(xs),
            "stdev":statistics.pstdev(xs) if len(xs)>1 else 0.0,
            "min":xs[0],"p25":q(.25),"median":statistics.median(xs),
            "p75":q(.75),"max":xs[-1]}

def correlation(xs,ys):
    pairs=_pairs(xs,ys)
    if len(pairs)<3: return None
    mx=statistics.fmean(p[0] for p in pairs); my=statistics.fmean(p[1] for p in pairs)
    num=sum((x-mx)*(y-my) for x,y in pairs)
    den=math.sqrt(sum((x-mx)**2 for x,y in pairs)*sum((y-my)**2 for x,y in pairs))
    return num/den if den else None

def linear_regression(xs,ys):
    pairs=_pairs(xs,ys)
    if len(pairs)<2: return None
    mx=statistics.fmean(p[0] for p in pairs); my=statistics.fmean(p[1] for p in pairs)
    den=sum((x-mx)**2 for x,y in pairs)
    if not den: return None
    slope=sum((x-mx)*(y-my) for x,y in pairs)/den
    return {"slope":slope,"intercept":my-slope*mx,"n":len(pairs),
            "r":correlation([p[0] for p in pairs],[p[1] for p in pairs])}

def describe_csv(text):
    if not isinstance(text,str): raise ValueError("text must be str")
    rows=list(csv.DictReader(io.StringIO(text)))
    out={"rows":len(rows),"columns":{}}
    for col in (rows[0].keys() if rows else []):
        vals=[r[col] for r in rows]
        nums=[]
        for v in vals:
            try:
                x=float(v)
                if math.isfinite(x): nums.append(x)
            except (TypeError,ValueError): pass
        out["columns"][col]={"missing":sum(1 for v in vals if v in (None,"")),
                             "numeric":describe(nums) if len(nums)>=max(2,len(vals)//2) else None,
                             "distinct":len(set(vals))}
    return out

# ---------- finance ----------
def npv(rate,cashflows):
    rate=_num(rate,"rate")
    if rate<=-1: raise ValueError("rate must be > -1")
    if isinstance(cashflows,(str,bytes,dict)) or cashflows is None:
        raise ValueError("cashflows must be a collection of numbers")
    cfs=[_num(c,"cashflow") for c in cashflows]
    return sum(cf/(1+rate)**i for i,cf in enumerate(cfs))

def irr(cashflows,lo=-0.9,hi=10.0):
    lo,hi=_num(lo,"lo"),_num(hi,"hi")
    if lo<=-1 or hi<=lo: raise ValueError("need -1 < lo < hi")
    if isinstance(cashflows,(str,bytes,dict)) or cashflows is None:
        raise ValueError("cashflows must be a collection of numbers")
    cfs=[_num(c,"cashflow") for c in cashflows]
    if len(cfs)<2 or not (any(c<0 for c in cfs) and any(c>0 for c in cfs)):
        return None
    flo,fhi=npv(lo,cfs),npv(hi,cfs)
    if flo==0: return lo
    if fhi==0: return hi
    if flo*fhi>0: return None
    for _ in range(200):
        mid=(lo+hi)/2; fm=npv(mid,cfs)
        if flo*fm<=0: hi,fhi=mid,fm
        else: lo,flo=mid,fm
    return (lo+hi)/2

def pipeline_forecast(deals):
    """deals: [{amount, probability}] -> weighted + unweighted totals.
    Probability outside [0,1] is unmeasured, never a weighted claim."""
    if isinstance(deals,(str,bytes,dict)) or deals is None:
        raise ValueError("deals must be a collection of dicts")
    weighted=unweighted=0.0; n=0
    for d in deals:
        if not isinstance(d,dict) or "amount" not in d or "probability" not in d:
            raise ValueError("each deal needs amount and probability")
        amount=_num(d["amount"],"amount"); prob=_num(d["probability"],"probability")
        if not 0<=prob<=1: raise ValueError("probability must be in [0,1]")
        weighted+=amount*prob; unweighted+=amount; n+=1
    return {"weighted":weighted,"unweighted":unweighted,"n":n}

def risk_score(likelihood,impact):
    """1-5 scales -> score and band. Judgment inputs, arithmetic only.
    Off-scale or NaN inputs refuse instead of banding low."""
    likelihood,impact=_num(likelihood,"likelihood"),_num(impact,"impact")
    if not (1<=likelihood<=5 and 1<=impact<=5):
        raise ValueError("likelihood and impact must be in [1,5]")
    s=likelihood*impact
    return {"score":s,"band":"high" if s>=15 else "medium" if s>=6 else "low"}

def schedule_conflicts(events):
    """events: [{title,start,end}] ISO strings -> overlapping pairs.
    Inverted, blank or unparseable intervals refuse: they manufactured
    conflicts (or hid them) under lexicographic comparison."""
    from datetime import datetime
    if isinstance(events,(str,bytes,dict)) or events is None:
        raise ValueError("events must be a collection of dicts")
    ev=[]
    for e in events:
        if not isinstance(e,dict): raise ValueError("each event must be a dict")
        title,start,end=e.get("title"),e.get("start"),e.get("end")
        if not isinstance(title,str) or not title.strip():
            raise ValueError("event title must be non-blank str")
        try:
            st=datetime.fromisoformat(start); en=datetime.fromisoformat(end)
        except (TypeError,ValueError):
            raise ValueError("event start/end must be ISO strings")
        if (st.tzinfo is None)!=(en.tzinfo is None):
            raise ValueError("event start/end timezone awareness must match")
        if en<=st: raise ValueError("event end must be after start")
        ev.append((st,en,title))
    ev.sort(); out=[]
    for i,(st,en,title) in enumerate(ev):
        for st2,en2,title2 in ev[i+1:]:
            if st2<en: out.append((title,title2))
            else: break
    return out

# ---------- text / code ----------
def readability(text):
    words=re.findall(r"[A-Za-z']+",text); sents=[s for s in re.split(r"[.!?]+",text) if s.strip()]
    if not words or not sents: return {"words":len(words)}
    syl=sum(max(1,len(re.findall(r"[aeiouy]+",w.lower()))) for w in words)
    flesch=206.835-1.015*len(words)/len(sents)-84.6*syl/len(words)
    return {"words":len(words),"sentences":len(sents),
            "words_per_sentence":len(words)/len(sents),"flesch":round(flesch,1),
            "em_dashes":text.count("—")}

_SECRET=re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]")
def code_review_scan(source):
    findings=[]
    for i,line in enumerate(source.splitlines(),1):
        if _SECRET.search(line): findings.append((i,"possible secret literal"))
        if re.search(r"\b(TODO|FIXME|XXX)\b",line): findings.append((i,"TODO/FIXME"))
        if re.search(r"^\s*print\(",line): findings.append((i,"debug print"))
        if "eval(" in line or "exec(" in line: findings.append((i,"eval/exec"))
    return findings

# ---------- OOXML generation (editable formats, never PDF) ----------
def _zip(path,parts):
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        for name,content in parts.items(): z.writestr(name,content)
    return path

def write_docx(path,title,paragraphs):
    body=f'<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>{escape(title)}</w:t></w:r></w:p>'
    for p in paragraphs:
        style="Heading1" if p.startswith("# ") else None
        text=p[2:] if style else p
        pr=f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        body+=f'<w:p>{pr}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    doc=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
         f'<w:body>{body}</w:body></w:document>')
    ct=('<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
    rels=('<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    return _zip(path,{"[Content_Types].xml":ct,"_rels/.rels":rels,"word/document.xml":doc})

def write_pptx(path,slides):
    """slides: [(title,[bullets])]. Text slides only; slide rules and
    visual verification are playbook/operator responsibilities."""
    n=len(slides)
    ct=['<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>']
    for i in range(1,n+1):
        ct.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
    ct.append('</Types>')
    sld_ids="".join(f'<p:sldId id="{255+i}" r:id="rId{i}"/>' for i in range(1,n+1))
    pres=('<?xml version="1.0"?><p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
          f'<p:sldIdLst>{sld_ids}</p:sldIdLst></p:presentation>')
    pres_rels=['<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i in range(1,n+1):
        pres_rels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
    pres_rels.append('</Relationships>')
    parts={"[Content_Types].xml":"".join(ct),
           "_rels/.rels":('<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                          '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>'),
           "ppt/presentation.xml":pres,"ppt/_rels/presentation.xml.rels":"".join(pres_rels)}
    for i,(title,bullets) in enumerate(slides,1):
        paras=f'<a:p><a:r><a:rPr lang="en-US" sz="2800" b="1"/><a:t>{escape(title)}</a:t></a:r></a:p>'
        for b in bullets:
            paras+=f'<a:p><a:r><a:rPr lang="en-US" sz="1800"/><a:t>{escape(b)}</a:t></a:r></a:p>'
        parts[f"ppt/slides/slide{i}.xml"]=(
          '<?xml version="1.0"?><p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
          'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree>'
          '<p:sp><p:txBody><a:bodyPr/><a:lstStyle/>'+paras+'</p:txBody></p:sp>'
          '</p:spTree></p:cSld></p:sld>')
    return _zip(path,parts)

def write_xlsx(path,rows,sheet="Sheet1"):
    """rows: list of lists; strings starting with = are formulas.
    Uses openpyxl when available, else minimal stdlib OOXML.
    Always run libreoffice_pass() before delivery (see module doc)."""
    try:
        import openpyxl
        wb=openpyxl.Workbook(); ws=wb.active; ws.title=sheet
        for r in rows: ws.append(r)
        wb.save(path); return {"path":path,"engine":"openpyxl"}
    except ImportError:
        pass
    def col(i):
        s=""
        while i>=0: s=chr(65+i%26)+s; i=i//26-1
        return s
    body=""
    for ri,row in enumerate(rows,1):
        cells=""
        for ci,v in enumerate(row):
            ref=f"{col(ci)}{ri}"
            if isinstance(v,str) and v.startswith("="):
                cells+=f'<c r="{ref}"><f>{escape(v[1:])}</f><v>0</v></c>'
            elif isinstance(v,(int,float)):
                cells+=f'<c r="{ref}"><v>{v}</v></c>'
            elif v is not None:
                cells+=f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(v))}</t></is></c>'
        body+=f'<row r="{ri}">{cells}</row>'
    sheet_xml=('<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
               f'<sheetData>{body}</sheetData></worksheet>')
    wb_xml=('<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets><sheet name="{escape(sheet)}" sheetId="1" r:id="rId1"/></sheets></workbook>')
    ct=('<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
    rels=('<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    wb_rels=('<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
    _zip(path,{"[Content_Types].xml":ct,"_rels/.rels":rels,"xl/workbook.xml":wb_xml,
               "xl/_rels/workbook.xml.rels":wb_rels,"xl/worksheets/sheet1.xml":sheet_xml})
    return {"path":path,"engine":"stdlib-ooxml"}

def libreoffice_pass(path,outdir=None):
    """Convert xlsx through LibreOffice so formulas carry cached values.
    Returns dict with converted path or honest unavailable status."""
    exe=shutil.which("soffice") or shutil.which("libreoffice")
    if not exe: return {"status":"unavailable","reason":"soffice not found"}
    outdir=outdir or os.path.dirname(os.path.abspath(path))
    r=subprocess.run([exe,"--headless","--calc","--convert-to","xlsx",
                      "--outdir",outdir,path],capture_output=True,text=True,timeout=120)
    converted=os.path.join(outdir,os.path.splitext(os.path.basename(path))[0]+".xlsx")
    return {"status":"converted" if r.returncode==0 and os.path.exists(converted) else "failed",
            "path":converted,"stderr":r.stderr[-500:]}
