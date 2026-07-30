# yt2mp3

一个只在本机运行的 YouTube → MP3 小工具。运行命令后会自动打开网页，
粘贴单个 YouTube 视频链接即可下载 192 kbps MP3。

服务只监听 `127.0.0.1:5876`，不会对局域网或公网开放。

## 环境要求

- Python 3.10+
- [ffmpeg](https://ffmpeg.org/)（MP3 转码必需）
- [Deno](https://deno.com/)（建议安装，供 yt-dlp 解析 YouTube 签名）
- Chrome 中已登录 YouTube

macOS 可使用 Homebrew 安装系统依赖：

```bash
brew install ffmpeg deno pipx
```

## 安装

直接从 GitHub 安装：

```bash
pipx install git+https://github.com/stevenjia93/yt2mp3.git
```

也可以克隆后安装：

```bash
git clone https://github.com/stevenjia93/yt2mp3.git
cd yt2mp3
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
```

## 使用

```bash
yt2mp3
```

浏览器会自动打开 [http://127.0.0.1:5876](http://127.0.0.1:5876)。
粘贴 YouTube 链接并点击「下载 MP3」即可；按 `Ctrl+C` 停止服务。

YouTube 可能要求登录验证。本工具会从 Chrome 读取现有 cookie；
macOS 首次读取时可能弹出钥匙串授权，请选择允许。

也可以不安装命令，直接在仓库中运行：

```bash
PYTHONPATH=src python3 -m yt2mp3
```

## 开发与测试

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
PYTHONPATH=src python -m unittest discover -s tests -v
```

## 使用说明

请仅下载你有权保存的内容，并遵守 YouTube 服务条款及当地版权法律。

## License

[MIT](LICENSE)
