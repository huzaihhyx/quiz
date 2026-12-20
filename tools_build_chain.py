# -*- coding: utf-8 -*-
"""因子流水线·关键文档转网页 build 脚本 v2
v2 261221: tab改叫「因子流水线」·末步加填卡TBM回测台两件（台子说明+对账回执v04）·共9份。
用法: python3 tools_build_chain.py
把 hhyxL 内9份关键md转成 skill/chain/*.html 供工具箱"因子流水线"tab浏览。
来源md一律不动, 只读转写。
"""
import re, html, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path("/root/.openclaw/workspace/hhyxL/80-89-SJ-data")
OUT = ROOT / "skill" / "chain"
OUT.mkdir(parents=True, exist_ok=True)

DOCS = [
    ("chain1", "第1道·原始tick到parquet 标准文档 v01",
     SRC/"14-data-foundation/数据重做_第1道原始tick到parquet_标准文档_20261208_v01.md"),
    ("chain2", "第2道·parquet到1分钟汇聚 标准文档 v02",
     SRC/"14-data-foundation/数据重做_第2道parquet到1分钟汇聚_标准文档_20261208_v02.md"),
    ("chain3", "第3道·1分钟到3分钟聚合 标准文档 v02",
     SRC/"14-data-foundation/数据重做_第3道1分钟到3分钟聚合_标准文档_20261208_v02.md"),
    ("chain_duipai", "第3道·三分钟对拍通达信 报告 v03 (2026年7-8月·Au2612)",
     SRC/"14-data-foundation/数据重做_第3道黄金Au2612三分钟对拍通达信_报告_2026年7-8月_20261208_v03.md"),
    ("chain_pucha", "全历史完整性普查 报告 v01 (2011-2026)",
     SRC/"14-data-foundation/数据重做_au全历史_完整性普查_报告_2011-2026_261209_v01.md"),
    ("chain_wugui", "聚合对齐规范(屋规R1-R8) v1",
     SRC/"14-data-foundation/聚合对齐规范_v1.md"),
    ("chain_zhang", "黄金收尾五序·进度总账 v01",
     SRC/"14-data-foundation/数据重做_黄金收尾五序_进度总账_20261208_v01.md"),
    ("chain_m1", "末步·填卡TBM回测台说明（白银M1示范·怎么用）",
     SRC/"15-data-lake/30-39品种柜/33-白银AG/williams_line_v1/M1波动率突破_白银1分钟_TBM对账_261220_QQ4/README.md"),
    ("chain_huizhi", "末步·填卡TBM回测验证成绩单（对账回执v04·白银M1）",
     SRC/"15-data-lake/30-39品种柜/33-白银AG/williams_line_v1/M1波动率突破_白银1分钟_TBM对账_261220_QQ4/M1波动率突破_白银1分钟_对账回执_261220_v04.md"),
]

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#0f1420;color:#e8ecf3;padding:16px;max-width:860px;margin:0 auto}
a{color:#7fb8ff}
h1{font-size:20px;margin:8px 0 12px;color:#fff}
h2{font-size:17px;margin:16px 0 8px;color:#ffd866}
h3{font-size:15px;margin:12px 0 6px;color:#7fb8ff}
h4{font-size:14px;margin:10px 0 6px;color:#a8c6e8}
p{font-size:13.5px;line-height:1.75;color:#c3cede;margin:6px 0}
li{font-size:13.5px;line-height:1.7;color:#c3cede;margin:4px 0}
table{width:100%;border-collapse:collapse;font-size:12.5px;color:#c9d6ee;margin:8px 0;display:block;overflow-x:auto}
th{background:#1a2332;color:#7fb3e8;text-align:left;padding:6px 8px;border:1px solid #2a3a55;white-space:nowrap}
td{padding:6px 8px;border:1px solid #22304d;vertical-align:top}
blockquote{background:#141c2b;border-left:3px solid #3a6aa5;border-radius:8px;padding:8px 12px;margin:8px 0;color:#a9bdd9;font-size:13px}
code{background:#0d1117;border:1px solid #30363d;border-radius:5px;padding:1px 5px;font-family:Menlo,monospace;font-size:12px;color:#7ee787}
pre{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:10px 12px;margin:8px 0;overflow-x:auto}
pre code{border:none;padding:0;white-space:pre}
hr{border:none;border-top:1px solid #2a3a55;margin:12px 0}
.path{color:#5a6b85;font-size:11px;word-break:break-all}
.top{margin-bottom:12px}
"""

TPL = """<!DOCTYPE html>
<html lang="zh"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{title}</title><style>{css}</style></head><body>
<div class="top"><a href="../index.html#chain">← 返回 Skill工具箱·因子流水线</a></div>
{body}
<div class="path">源文件: {src}</div>
<div class="path" style="margin-top:4px">由因子流水线 build 脚本自动转写 · {stamp} · 大道</div>
</body></html>"""


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank">\1</a>', s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", s)
    return s


def md2html(md: str) -> str:
    out, para, table, listing, ltype, code, codebuf = [], [], [], [], None, False, []

    def flush_para():
        if para:
            out.append("<p>" + inline("".join(para)) + "</p>")
            para.clear()

    def flush_table():
        if not table:
            return
        rows = []
        for ln in table:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
                continue
            rows.append(cells)
        if rows:
            h = ["<table>"]
            h.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>")
            for r in rows[1:]:
                r = r + [""] * (len(rows[0]) - len(r))
                h.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r[: len(rows[0])]) + "</tr>")
            h.append("</table>")
            out.append("".join(h))
        table.clear()

    def flush_list():
        if listing:
            tag = "ol" if ltype == "ol" else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in listing) + f"</{tag}>")
            listing.clear()

    for raw in md.splitlines():
        ln = raw.rstrip()
        if code:
            if ln.strip().startswith("```"):
                out.append("<pre><code>" + html.escape("\n".join(codebuf)) + "</code></pre>")
                codebuf.clear()
                code = False
            else:
                codebuf.append(ln)
            continue
        if ln.strip().startswith("```"):
            flush_para(); flush_table(); flush_list()
            code = True
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            flush_para(); flush_table(); flush_list()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>" + inline(m.group(2)) + f"</h{lvl}>")
            continue
        if ln.strip().startswith(">"):
            flush_para(); flush_table(); flush_list()
            out.append("<blockquote>" + inline(ln.strip().lstrip(">").strip()) + "</blockquote>")
            continue
        if re.fullmatch(r"\s*-{3,}\s*", ln):
            flush_para(); flush_table(); flush_list()
            out.append("<hr>")
            continue
        if ln.strip().startswith("|"):
            flush_para(); flush_list()
            table.append(ln)
            continue
        flush_table()
        m = re.match(r"^\s*([-*])\s+(.*)$", ln)
        if m:
            flush_para()
            if ltype == "ol":
                flush_list()
            ltype = "ul"
            listing.append(m.group(2))
            continue
        m = re.match(r"^\s*(\d+)[.、]\s+(.*)$", ln)
        if m:
            flush_para()
            if ltype == "ul":
                flush_list()
            ltype = "ol"
            listing.append(m.group(2))
            continue
        flush_list()
        if not ln.strip():
            flush_para()
            continue
        para.append(ln)
    flush_para(); flush_table(); flush_list()
    if codebuf:
        out.append("<pre><code>" + html.escape("\n".join(codebuf)) + "</code></pre>")
    return "\n".join(out)


def main():
    stamp = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")
    made = []
    for slug, title, src in DOCS:
        if not src.exists():
            print(f"[缺] {src}")
            sys.exit(1)
        body = md2html(src.read_text(encoding="utf-8"))
        page = TPL.format(title=html.escape(title), css=CSS, body=body,
                          src=html.escape(str(src)), stamp=stamp)
        p = OUT / f"{slug}.html"
        p.write_text(page, encoding="utf-8")
        made.append((slug, title, p, len(page)))
    for slug, title, p, n in made:
        print(f"[ok] {slug}.html {n}B  {title}")


if __name__ == "__main__":
    main()
