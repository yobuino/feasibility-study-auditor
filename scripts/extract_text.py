#!/usr/bin/env python3
"""
extract_text.py - turn the documents under audit into ONE line-addressable text file.

Why: every finding in the audit cites "L<start>-<end>" line numbers and a short
quote. score_audit.py later verifies each quote against this exact file, so the
audit can never cite text that is not in the document.

Usage:
    python3 extract_text.py <file> [<file> ...] --out <dir>

Writes:
    <dir>/document.txt            line-addressable text (markers: [[FILE]], [[PAGE n]], [[SHEET x]], [[TABLE n]], [[SLIDE n]])
    <dir>/extraction_report.json  words, pages, sheets, formulas, warnings, sha256 of inputs

Supported: .docx .pdf .xlsx .xlsm .csv .tsv .md .txt .pptx
Not supported (convert first, e.g. `soffice --headless --convert-to docx file.doc`): .doc .xls .ppt .pages .numbers
Core uses only the standard library; python-docx, openpyxl, pypdf and pdftotext are used when present.
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

MAX_ROWS_PER_SHEET = 3000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(s):
    if s is None:
        return ""
    s = str(s).replace("\u00a0", " ").replace("\r", "")
    return re.sub(r"[ \t]+", " ", s).strip()


def md_row(cells):
    return "| " + " | ".join(clean(c).replace("\n", " ") for c in cells) + " |"


# ------------------------------------------------------------------ DOCX
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_stdlib(path, report):
    lines, tcount = [], 0
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")

    def para_text(p):
        return clean("".join(t.text or "" for t in p.iter(W + "t")))

    for el in body:
        if el.tag == W + "p":
            style = el.find(W + "pPr/" + W + "pStyle")
            txt = para_text(el)
            if not txt:
                continue
            sv = style.get(W + "val") if style is not None else ""
            m = re.match(r"(?i)heading\s*(\d)", sv or "")
            lines.append(("#" * int(m.group(1)) + " " + txt) if m else txt)
        elif el.tag == W + "tbl":
            tcount += 1
            lines.append("[[TABLE %d]]" % tcount)
            for tr in el.iter(W + "tr"):
                lines.append(md_row([para_text_cell(tc) for tc in tr.findall(W + "tc")]))
    report["tables"] = report.get("tables", 0) + tcount
    return lines


def para_text_cell(tc):
    return " ".join(clean("".join(t.text or "" for t in p.iter(W + "t"))) for p in tc.iter(W + "p"))


def docx_extract(path, report):
    try:
        import docx  # python-docx
        from docx.table import Table
        from docx.text.paragraph import Paragraph
    except Exception:
        return docx_stdlib(path, report)
    d = docx.Document(path)
    lines, tcount = [], 0
    for child in d.element.body.iterchildren():
        tag = child.tag.split("}")[1]
        if tag == "p":
            p = Paragraph(child, d)
            txt = clean(p.text)
            if not txt:
                continue
            m = re.match(r"(?i)heading\s*(\d)", p.style.name or "")
            lines.append(("#" * int(m.group(1)) + " " + txt) if m else txt)
        elif tag == "tbl":
            tcount += 1
            lines.append("[[TABLE %d]]" % tcount)
            t = Table(child, d)
            for row in t.rows:
                seen, cells = set(), []
                for c in row.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc))
                    cells.append(c.text)
                lines.append(md_row(cells))
    report["tables"] = report.get("tables", 0) + tcount
    for s in d.sections:
        for part, name in ((s.header, "header"), (s.footer, "footer")):
            txt = clean(" ".join(p.text for p in part.paragraphs))
            if txt:
                lines.append("[%s] %s" % (name, txt))
    return lines


# ------------------------------------------------------------------ PDF
def pdf_extract(path, report):
    pages = []
    if shutil.which("pdftotext"):
        try:
            out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
            pages = out.split("\f")
            if pages and not pages[-1].strip():
                pages = pages[:-1]
        except Exception as e:
            report["warnings"].append("pdftotext failed: %s" % e)
    if not pages:
        try:
            from pypdf import PdfReader
            pages = [(pg.extract_text() or "") for pg in PdfReader(path).pages]
        except Exception as e:
            report["warnings"].append("No PDF text extractor worked (%s). Install poppler-utils or pypdf." % e)
            return []
    lines = []
    words = 0
    for i, pg in enumerate(pages, 1):
        lines.append("[[PAGE %d]]" % i)
        for ln in pg.splitlines():
            ln = clean(ln)
            if ln:
                lines.append(ln)
                words += len(ln.split())
    report["pages"] = report.get("pages", 0) + len(pages)
    if pages and words < 40 * len(pages):
        report["warnings"].append(
            "PDF has very little extractable text (%d words over %d pages): it is probably scanned. "
            "Run OCR (e.g. ocrmypdf) and re-extract; do NOT audit a document you cannot read." % (words, len(pages)))
    return lines


# ------------------------------------------------------------------ XLSX
def xlsx_openpyxl(path, report):
    import openpyxl
    lines = []
    wb_v = openpyxl.load_workbook(path, data_only=True, read_only=False)
    wb_f = openpyxl.load_workbook(path, data_only=False, read_only=False)
    for ws in wb_f.worksheets:
        wv = wb_v[ws.title]
        formulas = consts = nocache = 0
        lines.append("[[SHEET %s]]" % ws.title)
        shown = 0
        for r_f, r_v in zip(ws.iter_rows(), wv.iter_rows()):
            cells = []
            nonempty = False
            for cf, cv in zip(r_f, r_v):
                v = cv.value
                if isinstance(cf.value, str) and cf.value.startswith("="):
                    formulas += 1
                    if v is None:
                        nocache += 1
                elif isinstance(cf.value, (int, float)) and not isinstance(cf.value, bool):
                    consts += 1
                if v is not None and str(v).strip() != "":
                    nonempty = True
                if isinstance(v, float):
                    v = round(v, 6)
                cells.append("" if v is None else v)
            if nonempty:
                if shown < MAX_ROWS_PER_SHEET:
                    while cells and cells[-1] == "":
                        cells.pop()
                    lines.append("R%d: %s" % (r_f[0].row, md_row(cells)))
                shown += 1
        if shown > MAX_ROWS_PER_SHEET:
            report["warnings"].append("Sheet '%s' truncated to %d of %d non-empty rows." % (ws.title, MAX_ROWS_PER_SHEET, shown))
        report.setdefault("sheet_stats", []).append({
            "sheet": ws.title, "non_empty_rows": shown, "formulas": formulas,
            "numeric_constants": consts, "formulas_without_cached_value": nocache})
        if nocache:
            report["warnings"].append("Sheet '%s': %d formulas have no cached value (file never recalculated/saved by Excel). Values shown are blank; recalc with LibreOffice before auditing numbers." % (ws.title, nocache))
        if formulas == 0 and consts > 20:
            report["warnings"].append("Sheet '%s' has %d hardcoded numbers and no formulas: model may be a paste-values copy (traceability risk, see B3/F12/F13)." % (ws.title, consts))
    return lines


def xlsx_stdlib(path, report):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    lines = []
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        names = [s.get("name") for s in wb.find("m:sheets", ns)]
        sheets = sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml", n))
        for name, sp in zip(names, sheets):
            lines.append("[[SHEET %s]]" % name)
            root = ET.fromstring(z.read(sp))
            formulas = consts = 0
            for row in root.iter("{%s}row" % ns["m"]):
                cells = []
                for c in row.findall("m:c", ns):
                    v = c.find("m:v", ns)
                    f = c.find("m:f", ns)
                    if f is not None:
                        formulas += 1
                    val = "" if v is None else v.text
                    if c.get("t") == "s" and val != "":
                        val = shared[int(val)]
                    elif c.get("t") != "s" and f is None and val not in ("", None):
                        consts += 1
                    cells.append(val)
                if any(clean(x) for x in cells):
                    lines.append("R%s: %s" % (row.get("r"), md_row(cells)))
            report.setdefault("sheet_stats", []).append({"sheet": name, "formulas": formulas, "numeric_constants": consts})
    report["warnings"].append("openpyxl not installed: used basic XLSX reader (cell positions are not column-aligned).")
    return lines


def xlsx_extract(path, report):
    try:
        import openpyxl  # noqa: F401
        return xlsx_openpyxl(path, report)
    except ImportError:
        return xlsx_stdlib(path, report)


# ------------------------------------------------------------------ others
def csv_extract(path, report):
    delim = "\t" if path.lower().endswith(".tsv") else ","
    lines = ["[[TABLE 1]]"]
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        for i, row in enumerate(csv.reader(f, delimiter=delim)):
            if i >= MAX_ROWS_PER_SHEET:
                report["warnings"].append("CSV truncated at %d rows." % MAX_ROWS_PER_SHEET)
                break
            if any(clean(c) for c in row):
                lines.append(md_row(row))
    report["tables"] = report.get("tables", 0) + 1
    return lines


def pptx_extract(path, report):
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    lines = []
    with zipfile.ZipFile(path) as z:
        slides = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml", n)),
                        key=lambda n: int(re.findall(r"\d+", n)[0]))
        for i, n in enumerate(slides, 1):
            lines.append("[[SLIDE %d]]" % i)
            root = ET.fromstring(z.read(n))
            for p in root.iter(A + "p"):
                t = clean("".join(x.text or "" for x in p.iter(A + "t")))
                if t:
                    lines.append(t)
    report["pages"] = report.get("pages", 0) + len(slides)
    return lines


def text_extract(path, report):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return [clean(ln) for ln in f.read().splitlines()]


HANDLERS = {
    ".docx": docx_extract, ".pdf": pdf_extract, ".xlsx": xlsx_extract, ".xlsm": xlsx_extract,
    ".csv": csv_extract, ".tsv": csv_extract, ".md": text_extract, ".txt": text_extract,
    ".markdown": text_extract, ".pptx": pptx_extract,
}
UNSUPPORTED = {".doc": "soffice --headless --convert-to docx", ".xls": "soffice --headless --convert-to xlsx",
               ".ppt": "soffice --headless --convert-to pptx", ".pages": "export to .docx from Pages",
               ".numbers": "export to .xlsx from Numbers", ".odt": "soffice --headless --convert-to docx",
               ".ods": "soffice --headless --convert-to xlsx"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    report = {"extracted_at": datetime.datetime.now().isoformat(timespec="seconds"), "files": [], "warnings": []}
    all_lines = []
    ok = True
    for path in a.inputs:
        ext = os.path.splitext(path)[1].lower()
        entry = {"file": os.path.basename(path), "sha256": None, "status": "ok", "lines": 0}
        if not os.path.isfile(path):
            entry["status"] = "missing"
            report["warnings"].append("File not found: %s" % path)
            report["files"].append(entry)
            ok = False
            continue
        entry["sha256"] = sha256(path)
        if ext in UNSUPPORTED:
            entry["status"] = "unsupported"
            report["warnings"].append("%s is not supported directly. Convert first: %s" % (os.path.basename(path), UNSUPPORTED[ext]))
            report["files"].append(entry)
            ok = False
            continue
        if ext not in HANDLERS:
            entry["status"] = "unsupported"
            report["warnings"].append("Unknown extension '%s' for %s." % (ext, os.path.basename(path)))
            report["files"].append(entry)
            ok = False
            continue
        try:
            lines = HANDLERS[ext](path, report)
        except Exception as e:
            entry["status"] = "error"
            report["warnings"].append("Failed to read %s: %s" % (os.path.basename(path), e))
            report["files"].append(entry)
            ok = False
            continue
        all_lines.append("[[FILE %s]]" % os.path.basename(path))
        all_lines.extend(lines)
        entry["lines"] = len(lines)
        report["files"].append(entry)

    text = "\n".join(all_lines) + "\n"
    out_txt = os.path.join(a.out, "document.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(text)
    words = len(re.findall(r"\w+", text))
    report.update({"document_txt": out_txt, "document_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                   "total_lines": len(text.splitlines()), "total_words": words})
    if words < 150:
        report["warnings"].append("Fewer than 150 words extracted: the audit would be unreliable. Check the input files.")
    with open(os.path.join(a.out, "extraction_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("Extracted %d lines / %d words -> %s" % (report["total_lines"], words, out_txt))
    for w in report["warnings"]:
        print("WARNING:", w)
    sys.exit(0 if ok and words >= 150 else 2)


if __name__ == "__main__":
    main()
