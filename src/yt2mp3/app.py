# yt2mp3 — 本地网页版 YouTube → MP3
import re
import shutil
import sys
import tempfile
import threading
import webbrowser
from pathlib import Path

import yt_dlp
from flask import Flask, after_this_request, jsonify, request, send_file

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>yt2mp3</title>
<style>
  :root { --bg:#101014; --fg:#e8e6e0; --dim:#8a877f; --line:#2a2a30; --accent:#e8b04b; }
  * { box-sizing:border-box; }
  body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
         background:var(--bg); color:var(--fg);
         font:16px/1.6 -apple-system, "Helvetica Neue", sans-serif; }
  main { width:min(560px, 92vw); }
  h1 { font:italic 600 28px Georgia, serif; letter-spacing:.5px; margin:0 0 4px; }
  h1 span { color:var(--accent); }
  p.sub { color:var(--dim); margin:0 0 28px; font-size:14px; }
  .row { display:flex; gap:10px; }
  input { flex:1; padding:12px 14px; border:1px solid var(--line); border-radius:8px;
          background:#17171c; color:var(--fg); font-size:15px; outline:none; }
  input:focus { border-color:var(--accent); }
  button { padding:12px 20px; border:0; border-radius:8px; background:var(--accent);
           color:#1a1408; font-weight:600; font-size:15px; cursor:pointer; }
  button:disabled { opacity:.5; cursor:wait; }
  #status { margin-top:16px; font-size:14px; color:var(--dim); min-height:1.6em; }
  #status.err { color:#e07a6a; }
</style>
</head>
<body>
<main>
  <h1>yt<span>2</span>mp3</h1>
  <p class="sub">粘贴 YouTube 链接，转成 MP3 后自动下载</p>
  <div class="row">
    <input id="url" placeholder="https://www.youtube.com/watch?v=..." autofocus>
    <button id="go" onclick="run()">下载 MP3</button>
  </div>
  <div id="status"></div>
</main>
<script>
async function run() {
  const url = document.getElementById('url').value.trim();
  const btn = document.getElementById('go');
  const st = document.getElementById('status');
  if (!url) { st.textContent = '先粘贴一个链接'; return; }
  btn.disabled = true;
  st.className = '';
  st.textContent = '下载并转换中…（长视频可能要等一会）';
  try {
    const res = await fetch('/download', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({url})
    });
    if (!res.ok) {
      const e = await res.json().catch(() => ({}));
      throw new Error(e.error || '服务端出错 (' + res.status + ')');
    }
    const blob = await res.blob();
    const cd = res.headers.get('Content-Disposition') || '';
    const m = cd.match(/filename\\*=UTF-8''(.+)/);
    const name = m ? decodeURIComponent(m[1]) : 'audio.mp3';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    a.click();
    URL.revokeObjectURL(a.href);
    st.textContent = '完成：' + name;
  } catch (err) {
    st.className = 'err';
    st.textContent = '失败：' + err.message;
  } finally {
    btn.disabled = false;
  }
}
document.getElementById('url').addEventListener('keydown', e => {
  if (e.key === 'Enter') run();
});
</script>
</body>
</html>"""


@app.get("/")
def index():
    return PAGE


@app.post("/download")
def download():
    url = (request.get_json(silent=True) or {}).get("url", "").strip()
    if not re.match(r"^https?://", url):
        return jsonify(error="链接格式不对"), 400

    tmpdir = Path(tempfile.mkdtemp(prefix="yt2mp3_"))

    @after_this_request
    def cleanup(response):
        shutil.rmtree(tmpdir, ignore_errors=True)
        return response

    opts = {
        "format": "bestaudio/best",
        "outtmpl": str(tmpdir / "%(title)s.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "noplaylist": True,
        "quiet": True,
        "cookiesfrombrowser": ("chrome",),
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.extract_info(url, download=True)
    except yt_dlp.utils.DownloadError as e:
        return jsonify(error=str(e).split(";")[0][:200]), 500

    mp3s = list(tmpdir.glob("*.mp3"))
    if not mp3s:
        return jsonify(error="转换后没有找到 mp3 文件"), 500
    f = mp3s[0]
    return send_file(f, as_attachment=True, download_name=f.name)


def main():
    missing = [t for t in ("ffmpeg", "deno") if shutil.which(t) is None]
    if "ffmpeg" in missing:
        sys.exit("缺少 ffmpeg（转 MP3 必需）。Mac 上运行: brew install ffmpeg")
    if "deno" in missing:
        print("提示: 未找到 deno（YouTube 签名求解需要），建议 brew install deno")

    addr = "http://127.0.0.1:5876"
    print(f"yt2mp3 运行中: {addr}  (Ctrl+C 退出)")
    threading.Timer(1.0, lambda: webbrowser.open(addr)).start()
    app.run(host="127.0.0.1", port=5876)


if __name__ == "__main__":
    main()
