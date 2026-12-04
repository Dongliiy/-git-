"""Generate a standalone dark-mode HTML preview page simulating the AULA Nova75 1.14" screen & rotary knob."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from nova75_gif.core import inspect_gif


def build_preview_html(gif_dir: Path, out_html: Path) -> Path:
    gif_dir = gif_dir.resolve()
    out_html = out_html.resolve()
    out_html.parent.mkdir(parents=True, exist_ok=True)

    items: List[dict] = []
    for p in sorted(gif_dir.glob("*.gif")):
        rep = inspect_gif(p)
        rel = p.relative_to(out_html.parent) if p.is_relative_to(out_html.parent) else p
        items.append({
            "name": p.name,
            "src": rel.as_posix() if not str(rel).startswith(("C:", "D:", "/")) else p.as_uri(),
            "frames": rep.frames,
            "size": f"{rep.width}x{rep.height}",
            "durs": rep.durations_ms,
            "kb": rep.total_kb,
            "avg_kb": round(rep.avg_frame_bytes / 1024, 1),
            "status": rep.status,
            "warnings": rep.warnings,
        })

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AULA Nova75 GIF Studio · 预览与体检</title>
  <style>
    :root {{ --bg:#0a0b12; --card:#131622; --border:#252a40; --text:#eef1fa; --muted:#939bb8; --green:#52ff6a; --warn:#ffd166; --fail:#ff5c77; --accent:#a66cff; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; padding:28px 20px 60px; background:radial-gradient(circle at top,#171a2e 0%,var(--bg) 52%); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; }}
    .wrap {{ max-width:1200px; margin:0 auto; }}
    header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:16px; padding-bottom:16px; border-bottom:1px solid var(--border); margin-bottom:22px; }}
    h1 {{ margin:0 0 6px; font-size:23px; }}
    .sub {{ margin:0; color:var(--muted); font-size:13.5px; }}
    .modes {{ display:flex; gap:8px; }}
    .btn {{ background:#181c2c; color:var(--text); border:1px solid var(--border); border-radius:999px; padding:6px 14px; font-size:12.5px; cursor:pointer; }}
    .btn.active {{ background:#2b2149; border-color:var(--accent); }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(350px,1fr)); gap:18px; }}
    .card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:16px; display:flex; flex-direction:column; gap:12px; }}
    .head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; }}
    .title {{ font-size:14.5px; font-weight:600; word-break:break-all; }}
    .badge {{ font-size:11px; padding:2px 9px; border-radius:999px; font-weight:600; }}
    .badge.PASS {{ background:#142b20; color:var(--green); border:1px solid #265940; }}
    .badge.WARN {{ background:#332a14; color:var(--warn); border:1px solid #665224; }}
    .badge.FAIL {{ background:#361620; color:var(--fail); border:1px solid #6e2638; }}
    .stage {{ background:#07080d; border:1px solid #1e2336; border-radius:12px; padding:16px; display:flex; justify-content:center; align-items:center; min-height:175px; }}
    .bezel {{ display:inline-flex; align-items:center; gap:14px; padding:10px 14px; border-radius:12px; background:linear-gradient(145deg,#252938,#14161f); border:1px solid #353b52; }}
    .tft {{ padding:4px; background:#030306; border-radius:6px; border:1px solid #2b3044; line-height:0; }}
    .tft img {{ display:block; border-radius:3px; }}
    .knob {{ width:36px; height:36px; border-radius:50%; background:radial-gradient(circle at 35% 35%,#4a4f63,#1d202b 70%); border:2px solid #59607a; }}
    body.m-real .tft img {{ width:120px; height:67.5px; }}
    body.m-native .tft img {{ width:240px; height:135px; }}
    body.m-zoom .tft img {{ width:320px; height:180px; }}
    body.m-zoom .knob {{ display:none; }}
    .meta {{ display:flex; flex-wrap:wrap; gap:6px; font-size:11.5px; color:#b7bfd8; }}
    .pill {{ background:#191d2d; border:1px solid #272e45; padding:2px 7px; border-radius:6px; font-family:ui-monospace,Consolas,monospace; }}
    .warn-list {{ margin:0; padding-left:18px; color:var(--warn); font-size:12px; line-height:1.5; }}
  </style>
</head>
<body class="m-native">
  <div class="wrap">
    <header>
      <div>
        <h1>AULA Nova75 GIF Studio · 本地预览与硬件体检</h1>
        <p class="sub">自动检测分辨率、总帧数、帧间隔与单帧压缩体积（黄金安全线：≤44 帧 · 80ms · 单帧 ≤8.5 KB）</p>
      </div>
      <div class="modes">
        <button class="btn" data-m="m-real">1.14" 实体观感</button>
        <button class="btn active" data-m="m-native">240×135 原生</button>
        <button class="btn" data-m="m-zoom">放大检阅</button>
      </div>
    </header>
    <main class="grid" id="grid"></main>
  </div>
  <script>
    const ITEMS = {json.dumps(items, ensure_ascii=False)};
    const grid = document.getElementById("grid");
    ITEMS.forEach(it => {{
      const card = document.createElement("section");
      card.className = "card";
      const warns = it.warnings.length ? `<ul class="warn-list">${{it.warnings.map(w => `<li>${{w}}</li>`).join("")}}</ul>` : "";
      card.innerHTML = `
        <div class="head"><div class="title">${{it.name}}</div><span class="badge ${{it.status}}">${{it.status}}</span></div>
        <div class="stage"><div class="bezel"><div class="tft"><img src="${{it.src}}" alt="${{it.name}}" /></div><div class="knob"></div></div></div>
        <div class="meta">
          <span class="pill">${{it.size}}</span>
          <span class="pill">${{it.frames}} 帧</span>
          <span class="pill">${{it.durs.join("/")}} ms</span>
          <span class="pill">单帧 ${{it.avg_kb}} KB</span>
          <span class="pill">总 ${{it.kb}} KB</span>
        </div>${{warns}}
      `;
      grid.appendChild(card);
    }});
    document.querySelectorAll(".btn[data-m]").forEach(b => b.onclick = () => {{
      document.body.className = b.dataset.m;
      document.querySelectorAll(".btn[data-m]").forEach(x => x.classList.toggle("active", x === b));
    }});
  </script>
</body>
</html>
"""
    out_html.write_text(html, encoding="utf-8")
    return out_html
