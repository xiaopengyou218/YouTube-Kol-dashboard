#!/usr/bin/env python3
import os
import subprocess
import re
import datetime as dt
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
from flask import Flask, request, render_template_string

APP = Flask(__name__)
PYTHON_BIN = "/usr/bin/python3"
PORT = int(os.environ.get("YTKOL_PORT", "5177"))
SCRIPT_PATH = str(PROJECT_ROOT / "scripts" / "fetch_youtube_hypershell.py")
DEFAULT_OUT = str(PROJECT_ROOT / "dashboard_{keyword}_{datetime}.xlsx")
DEFAULT_KEY_FILE = ".yt_api_key"

HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>YouTube KOL Collector</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --card: #ffffff;
      --text: #111111;
      --muted: #5f6368;
      --border: #e6e8eb;
      --accent: #1a1a1a;
      --pill: #f1f3f5;
      --shadow: 0 12px 30px rgba(0,0,0,0.06);
    }
    * { box-sizing: border-box; }
    body {
      font-family: "IBM Plex Sans", "Source Sans 3", "Noto Sans", sans-serif;
      background: var(--bg);
      color: var(--text);
      margin: 0;
      padding: 40px 24px;
    }
    .container { max-width: 980px; margin: 0 auto; }
    .header { margin-bottom: 20px; }
    .title { font-size: 28px; font-weight: 700; letter-spacing: 0.2px; }
    .subtitle { color: var(--muted); margin-top: 6px; }
    .grid { display: grid; grid-template-columns: 1.3fr 0.9fr; gap: 18px; }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px;
      box-shadow: var(--shadow);
    }
    .section-title { font-weight: 600; margin-bottom: 12px; }
    label { display: block; margin-top: 12px; font-weight: 600; }
    input[type=text], input[type=number] {
      width: 100%; padding: 10px 12px; margin-top: 6px;
      border-radius: 10px; border: 1px solid var(--border);
      background: #fff; font-size: 14px;
    }
    .row { margin-top: 10px; }
    .btn {
      margin-top: 14px; padding: 10px 14px; border-radius: 10px;
      border: 1px solid #111; background: #111; color: #fff; cursor: pointer;
      font-weight: 600;
    }
    .btn.secondary {
      border: 1px solid var(--border); background: #fff; color: #111;
    }
    .note { color: var(--muted); font-size: 12px; margin-top: 6px; }
    .pill { display: inline-block; padding: 6px 10px; border-radius: 999px; background: var(--pill); margin-right: 6px; font-size: 12px; }
    .kv { font-size: 13px; color: var(--muted); margin-top: 8px; }
    .kv b { color: #111; }
    .log { white-space: pre-wrap; background: #f7f7f8; padding: 12px; margin-top: 12px; border-radius: 10px; border: 1px solid var(--border); }
    details { margin-top: 18px; background: #fafafa; padding: 12px; border: 1px solid var(--border); border-radius: 10px; }
    summary { cursor: pointer; font-weight: 600; }
    code { background: #f0f0f0; padding: 2px 4px; border-radius: 6px; }
    .actions { display: flex; gap: 10px; align-items: center; }
    .stop-status { font-size: 12px; color: var(--muted); margin-left: 8px; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="title">YouTube KOL Collector</div>
      <div class="subtitle">Notion 风格的可视化采集面板，支持多关键词与字幕筛选</div>
    </div>

    <div class="grid">
      <div class="card">
        <div class="section-title">输入参数</div>
        <form method="post" id="runForm">
          <label>关键词 (query)</label>
          <input type="text" name="query" value="{{query}}" placeholder="hypershell, exoskeleton, wearable robot" />

          <label>过滤关键词 (filter，可选)</label>
          <input type="text" name="filter" value="{{filter}}" placeholder="hypershell, exoskeleton, wearable robot" />

          <label>数量 (count)</label>
          <input type="number" name="count" value="{{count}}" min="1" max="500" />

          <label>启用字幕过滤</label>
          <div class="row">
            <input type="checkbox" name="caption" {% if caption %}checked{% endif %} /> 仅保留字幕中包含过滤关键词的视频
            <div class="note">示例：过滤词 hypershell，标题只有 exoskeleton，字幕出现 hypershell → 勾选后保留</div>
          </div>

          <label>输出文件路径</label>
          <input type="text" name="out" value="{{out}}" />

          <label>API Key 文件路径</label>
          <input type="text" name="keyfile" value="{{keyfile}}" />
          <div class="note">默认读取 .yt_api_key（放在项目根目录）</div>

          <div class="actions">
            <button class="btn" type="submit">运行</button>
            <button class="btn secondary" type="button" id="stopBtn">停止服务</button>
            <button class="btn secondary" type="button" id="killPortBtn">关闭端口 5177</button>
            <span class="stop-status" id="stopStatus"></span>
          </div>
        </form>
      </div>

      <div class="card">
        <div class="section-title">运行概览</div>
        <div class="pill">端口：{{port}}</div>
        {% if port_note %}<div class="pill">{{port_note}}</div>{% endif %}
        <div class="kv"><b>关键词：</b>{{query}}</div>
        <div class="kv"><b>过滤关键词：</b>{{filter if filter else '未设置'}}</div>
        <div class="kv"><b>输出文件：</b>{{out}}</div>
<div class="kv"><b>数据库文件：</b>{{database_out}}</div>
<div class="kv"><b>最新生成文件：</b>{{latest_files}}</div>
        <div class="kv"><b>数据库文件：</b>{{database_out}}</div>
        <div class="note">如端口被占用，系统会自动切换端口并显示在此处。</div>
      </div>
    </div>

    {% if log %}
    <div class="card" style="margin-top:16px;">
      <div class="section-title">运行日志</div>
      <div class="log">{{log}}</div>
    </div>
    {% endif %}

    <details>
      <summary>使用说明 / Help</summary>
      <p><strong>准备工作（只需一次）</strong></p>
      <ol>
        <li>在项目根目录创建 API Key 文件：<code>.yt_api_key</code>，内容只写一行你的 YouTube Data API Key。</li>
        <li>安装依赖：<code>python3 -m pip install flask openpyxl</code></li>
        <li>如需字幕过滤：<code>python3 -m pip install youtube-transcript-api</code></li>
      </ol>
      <p><strong>字段说明</strong></p>
      <ul>
        <li><strong>关键词 (query)</strong>：搜索关键词，多个用英文逗号分隔。</li>
        <li><strong>过滤关键词 (filter)</strong>：进一步筛选关键词（标题/简介/频道名）。</li>
        <li><strong>字幕过滤</strong>：勾选后仅保留“字幕中包含过滤关键词”的视频。</li>
        <li><strong>输出文件路径</strong>：Excel 输出路径。</li>
      </ul>
      <p><strong>运行方式</strong></p>
      <p>填写完成点击 <strong>运行</strong>，日志会显示在页面下方，文件会保存到输出路径。</p>
    </details>
  </div>

  <script>
    const stopBtn = document.getElementById('stopBtn');
    if (stopBtn) {
      stopBtn.addEventListener('click', async () => {
        const status = document.getElementById('stopStatus');
        status.textContent = '正在停止...';
        try {
          await fetch('/shutdown', { method: 'POST' });
          status.textContent = '已停止服务';
          setTimeout(() => { window.close(); }, 800);
        } catch (e) {
          status.textContent = '停止失败，可直接关闭窗口';
        }
      });
    }
  </script>
</body>
</html>
"""





@APP.route("/kill_port", methods=["POST"])
def kill_port():
    try:
        import subprocess
        subprocess.run(["/bin/zsh", "-c", "lsof -tiTCP:5177 -sTCP:LISTEN | xargs kill -9"], check=False)
        return "Killed", 200
    except Exception as e:
        return str(e), 500

@APP.route("/shutdown", methods=["POST"])
def make_output_path(query):
    now = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    raw_keys = [k.strip() for k in (query or "query").split(",") if k.strip()]
    raw_keys = raw_keys[:2]
    keyword = "_".join([re.sub(r"[^a-zA-Z0-9_-]+", "_", k) for k in raw_keys]) or "query"
    return str(PROJECT_ROOT / f"dashboard_{keyword}_{now}.xlsx")


def shutdown():
    func = request.environ.get("werkzeug.server.shutdown")
    if func is None:
        return "Server not running with Werkzeug", 500
    func()
    return "Shutting down"

@APP.route("/", methods=["GET", "POST"])
def index():
    data = {
        "query": "hypershell, exoskeleton, wearable robot",
        "filter": "",
        "count": 100,
        "caption": False,
        "out": DEFAULT_OUT,
        "keyfile": DEFAULT_KEY_FILE,
        "log": "",
        "latest_files": "",
    }
    if request.method == "POST":
        data["query"] = request.form.get("query", "").strip()
        data["filter"] = request.form.get("filter", "").strip()
        data["count"] = int(request.form.get("count", 100))
        data["caption"] = request.form.get("caption") == "on"
        data["out"] = request.form.get("out", DEFAULT_OUT).strip()
        if data["out"] == DEFAULT_OUT or "{keyword}" in data["out"] or "{datetime}" in data["out"]:
            data["out"] = make_output_path(data["query"])
        # Build default output name if user keeps template
        if data["out"] == DEFAULT_OUT:
            now = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
            keyword = (data["query"] or "query").split(",")[0].strip().replace(" ", "_")
            data["out"] = f"/Users/charles/Documents/codex_vibe_coding/skillwithSpreadSheet/dashboard_{keyword}_{now}.xlsx"
        data["keyfile"] = request.form.get("keyfile", DEFAULT_KEY_FILE).strip()

        # Resolve key file path. If relative, treat it as project root.
        key_path = data["keyfile"]
        if key_path and not os.path.isabs(key_path):
            key_path = os.path.join(PROJECT_ROOT, key_path)

        env = os.environ.copy()
        env["YT_API_KEY_FILE"] = key_path
        cmd = [PYTHON_BIN, SCRIPT_PATH]
        if data["query"]:
            cmd.append(f"--query={data['query']}")
        if data["filter"]:
            cmd.append(f"--filter={data['filter']}")
        if data["count"]:
            cmd.append(f"--count={data['count']}")
        if data["out"]:
            cmd.append(f"--out={data['out']}")
        if data["caption"]:
            cmd.append("--caption-filter")

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=Path(SCRIPT_PATH).parent)
            out = result.stdout.strip()
            err = result.stderr.strip()
            data["log"] = (out + "\n" + err).strip()
        except Exception as e:
            data["log"] = f"Error: {e}"

    data["port"] = PORT
    data["port_note"] = "自动切换端口" if PORT != 5177 else ""
    if data.get("out") and isinstance(data["out"], str):
        if "dashboard_" in data["out"]:
            data["database_out"] = data["out"].replace("dashboard_", "database_", 1)
        else:
            data["database_out"] = data["out"]
    else:
        data["database_out"] = ""
    return render_template_string(HTML, **data)


if __name__ == "__main__":
    APP.run(host="127.0.0.1", port=PORT, debug=False)
