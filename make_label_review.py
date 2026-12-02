"""
Build output/label_review.md: a sheet for a person to check every reference label
against the source text. Each present label shows its quote in context; each
empty label shows full-text keyword hits as evidence that the term is absent.

Also writes output/label_review.xlsx with a drop-down column for the reviewer's
decision; read it back with `python make_label_review.py --read`.

Usage:
    python make_label_review.py          # needs openpyxl for the .xlsx
    python make_label_review.py --read   # summarise the reviewer's decisions
"""
import json
import re
from pathlib import Path

import covenant_extraction as ce
import extraction_eval as ev

HERE = Path(__file__).parent
OUT = HERE / "output" / "label_review.md"
XLSX = HERE / "output" / "label_review.xlsx"
CHOICES = ("同意", "不同意")
CONTEXT = 300

ABSENCE_SEARCH = {
    "max_leverage_ratio": r"Leverage Ratio[^.;]{0,200}?(?:exceed|in excess of|greater than)",
    "min_coverage_ratio": r"(?:Coverage Ratio|Interest Expense)[^.;]{0,200}?less than",
    "min_liquidity_usd": r"Liquidity[^.;]{0,200}?less than",
    "springing_trigger_usd": r"Availability\s+(?:is\s+)?less than",
    "maturity_date": r"“\s*(?:Maturity|Termination) Date\s*”\s*(?:means|has)",
}


def snippet(doc, start, end, width=CONTEXT):
    a, b = max(0, start - width), min(len(doc.text), end + width)
    return f"…{doc.text[a:start]}**{doc.text[start:end]}**{doc.text[end:b]}…".replace("\n", " ")


def present_block(doc, label):
    spans = doc.find_quote(label["quote"])
    if not spans:
        return "> ⚠️ 引文在原文中未找到\n"
    s, e = spans[0]
    page = doc.page_of(s)
    return (f"- 原文页码：{page if page else '未识别'}；引文出现次数：{len(spans)}\n"
            f"> {snippet(doc, s, e)}\n")


def absent_block(doc, field):
    hits = list(re.finditer(ABSENCE_SEARCH[field], doc.text))
    lines = [f"- 全文搜索 `{ABSENCE_SEARCH[field]}`：命中 {len(hits)} 处"]
    for m in hits[:3]:
        lines.append(f"> {snippet(doc, m.start(), m.end(), 200)}\n")
    if len(hits) > 3:
        lines.append(f"- （另有 {len(hits) - 3} 处未显示）")
    return "\n".join(lines) + "\n"


# Broader than the retrieval pattern (also matches "permit Liquidity"); used only for this review sheet.
CLAUSE = re.compile(r"[Pp]ermit\s+(?:the\s+)?(?:ratio\s+of\s+)?(?:[A-Z][A-Za-z ]{0,60}?)?(?:Ratio|Interest Expense|Liquidity)")


def covenant_clauses(doc):
    """Every 'permit ... Ratio / Interest Expense / Liquidity' clause, so a reviewer can see the full set."""
    lines, last_end = [], -1
    for m in CLAUSE.finditer(doc.text):
        if m.start() < last_end:
            continue
        end = doc.text.find(". ", m.end())
        end = len(doc.text) if end < 0 else min(end + 1, m.end() + 600)
        last_end = end
        lines.append(f"> {doc.text[max(0, m.start() - 80):end]}".replace("\n", " "))
    head = (f"**合同中所有“permit … Ratio / Liquidity”条款（共 {len(lines)} 处）。** 这份清单由关键词规则生成，"
            "也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。")
    return "\n\n".join([head] + lines) + "\n"


def checkbox():
    return "- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿\n"


def plain(md: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"【\1】", md, flags=re.S)
    return re.sub(r"^> ", "", text, flags=re.M).replace("`", "").strip()


def write_xlsx(rows, clauses, conventions):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "核对"
    headers = ["序号", "合同", "字段", "字段含义 / 约定", "参考答案", "原文证据（【】内为引文或命中处）", "EDGAR 链接",
               "判断（下拉选择）", "不同意时应改为", "备注"]
    widths = [6, 22, 26, 40, 18, 90, 20, 14, 18, 30]
    ws.append(headers)
    for r in rows:
        ws.append([r["no"], r["agreement"], r["field"], r["definition"], r["label"], r["evidence"], r["url"], "", "", ""])
    wrap = Alignment(wrap_text=True, vertical="top")
    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = w
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
        for c in row:
            c.alignment = wrap
    for c in ws[1]:
        c.font = Font(bold=True)
    fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="list", formula1='"' + ",".join(CHOICES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    for i in range(2, ws.max_row + 1):
        dv.add(f"H{i}")
        for col in "HIJ":
            ws[f"{col}{i}"].fill = fill
        ws.row_dimensions[i].height = 150
    ws.freeze_panes = "B2"

    info = wb.create_sheet("合同条款")
    info.append(["合同", "合同中所有“permit … Ratio / Liquidity”条款（关键词规则生成，可能有遗漏）"])
    for name, text in clauses:
        info.append([name, text])
    info.append([])
    info.append(["字段", "约定"])
    for k, v in conventions.items():
        info.append([k, v])
    info.column_dimensions["A"].width = 30
    info.column_dimensions["B"].width = 140
    for row in info.iter_rows():
        for c in row:
            c.alignment = wrap

    note = wb.create_sheet("说明", 0)
    for line in ["参考答案根据合同原文整理，还没有经过人工核对。",
                 "请在“核对”表的 H 列用下拉框选“同意”或“不同意”；不同意时在 I 列写应改成的值，J 列可写备注。",
                 "应为空（null）的格子：看原文证据里的全文搜索结果，确认合同里没有这类维持性 covenant。命中的若是定义、incurrence 测试或定价表，不算。",
                 "“合同条款”表列出每份合同全部的财务 covenant 条款，以及每个字段的约定。",
                 "改完保存后，运行 python3 make_label_review.py --read 汇总核对结果。",
                 "", "核对人：", "日期："]:
        note.append([line])
    note.column_dimensions["A"].width = 120
    wb.active = 1
    wb.save(XLSX)


def read_decisions():
    from openpyxl import load_workbook
    ws = load_workbook(XLSX)["核对"]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    done = [r for r in rows if r[7] in CHOICES]
    print(f"{len(done)}/{len(rows)} reviewed; disagreements:")
    for r in rows:
        if r[7] == "不同意":
            print(f"  #{r[0]} {r[1]} {r[2]}: label {r[4]!r} -> {r[8]!r} ({r[9] or ''})")
    for r in rows:
        if r[7] not in CHOICES:
            print(f"  not reviewed: #{r[0]} {r[1]} {r[2]}")


def main():
    core = json.loads(ev.GOLD.read_text())
    has = json.loads((HERE / "gold" / "HAS_2026_gold.json").read_text())
    out = ["# 参考答案人工核对表", "",
           "这些参考答案根据合同原文整理，**还没有经过人工核对**。请逐条对照下面的原文片段判断。",
           "",
           "- **有值的格子**：看加粗的引文是否支持这个数值，以及这个数值是否符合字段定义（定义见下方“字段约定”）。",
           "- **应为空（null）的格子**：看全文搜索的命中结果，确认合同里确实没有这一类维持性 covenant。命中的可能是定义、incurrence 测试或定价表，那些不算。",
           "- 有疑问时点开 EDGAR 链接查原文。全部核对完后，在文末填写核对人和日期。",
           "", "## 字段约定", ""]
    out += [f"- `{k}`：{v}" for k, v in core["conventions"].items()]
    out += ["", "---", "", "## 第一部分：6 份合同 × 5 个字段（跨合同抽取评估）", ""]
    n, rows, clauses = 0, [], []
    for key, labels in core["agreements"].items():
        src = ev.EVAL_SOURCES[key]
        doc = ev.load_eval_document(key)
        clause_md = covenant_clauses(doc)
        clauses.append((f"{src['borrower']} ({key})", plain(clause_md.split("\n\n", 1)[1] if "\n\n" in clause_md else "")))
        out += [f"### {src['borrower']}（{key}，{src['type']}）", "", f"EDGAR：<{src['url']}>", "", clause_md]
        for field, label in labels.items():
            n += 1
            value = label["value"]
            out.append(f"#### {n}. `{field}` = {value if value is not None else 'null（应为空）'}")
            if label.get("note"):
                out.append(f"- 说明：{label['note']}")
            block = present_block(doc, label) if value is not None else absent_block(doc, field)
            out.append(block)
            out.append(checkbox())
            rows.append({"no": n, "agreement": f"{src['borrower']} ({key})", "field": field,
                         "definition": core["conventions"][field] + (f" 说明：{label['note']}" if label.get("note") else ""),
                         "label": value if value is not None else "null（应为空）", "evidence": plain(block),
                         "url": src["url"]})
    out += ["---", "", "## 第二部分：Hasbro 13 个字段（原有抽取评估）", "",
            f"EDGAR：<{ce.SOURCES['HAS_2026']['url']}>", ""]
    doc = ce.load_document("HAS_2026")
    for field, label in has["fields"].items():
        n += 1
        out.append(f"#### {n}. `{field}` = {label['value']}")
        out.append(f"- 字段含义：{ce.FIELDS[field]['description']}")
        block = present_block(doc, label)
        out.append(block)
        out.append(checkbox())
        rows.append({"no": n, "agreement": "Hasbro, Inc. (HAS_2026, 13 字段)", "field": field,
                     "definition": ce.FIELDS[field]["description"], "label": label["value"], "evidence": plain(block),
                     "url": ce.SOURCES["HAS_2026"]["url"]})
    out += ["---", "", f"共 {n} 条。核对人：＿＿＿＿＿＿　　日期：＿＿＿＿＿＿　　不同意的条数：＿＿＿＿", ""]
    OUT.write_text("\n".join(out))
    print(f"{n} labels written to {OUT}")
    if XLSX.exists():
        print(f"{XLSX} already exists; not overwritten, so no review decisions are lost")
    else:
        write_xlsx(rows, clauses, core["conventions"])
        print(f"{n} labels written to {XLSX}")


if __name__ == "__main__":
    import sys
    read_decisions() if "--read" in sys.argv else main()
