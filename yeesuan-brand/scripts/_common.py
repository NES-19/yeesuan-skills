"""Shared helpers: brand constants, headless-Chrome rendering, cropping."""
import os, shutil, subprocess, tempfile, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGO_WHITE = (ASSETS / "logo-white.png").as_uri()
LOGO_BLUE = (ASSETS / "logo-blue.png").as_uri()
QR = (ASSETS / "qr-official.png").as_uri()

SANS = "'Source Han Sans SC','Noto Sans CJK SC','Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif"
SERIF = "'Source Han Serif SC','Noto Serif CJK SC','Noto Serif SC','Songti SC',serif"
INTER = "'Inter','Helvetica Neue',Arial,sans-serif"

# column -> (中文名, 英文标签, 光色, 光色 rgb, 正文强调色, 正文浅底)
COLUMNS = {
    "release": ("易算上新", "RELEASE", "#5B7CFF", "70,104,255", "#234CF8", "#EEF4FF"),
    "lesson":  ("算力课堂", "LESSON 01", "#46C4E6", "58,166,201", "#0E7FA3", "#E6F6FB"),
    "case":    ("案例实验室", "CASE STUDY", "#9580FF", "122,99,255", "#6A4FF5", "#F3F0FF"),
    "benefit": ("算力福利", "BENEFIT", "#FFA54A", "240,138,36", "#D96F0A", "#FFF3E6"),
    "insight": ("易算观察", "INSIGHT", "#C6D0F0", "150,170,230", "#234CF8", "#EEF4FF"),
    "event":   ("易算现场", "EVENT", "#2FD08A", "25,163,90", "#13874A", "#E7F6EE"),
}


def find_chrome():
    cands = [os.environ.get("CHROME_BIN"), "google-chrome", "google-chrome-stable", "chromium",
             "chromium-browser", "msedge",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
    for c in cands:
        if not c:
            continue
        p = shutil.which(c) or (c if os.path.exists(c) else None)
        if p:
            return p
    raise SystemExit("找不到 Chrome / Edge。请安装 Chrome，或设置环境变量 CHROME_BIN 指向浏览器可执行文件。")


def page(body, bg="transparent"):
    return ('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:%s}'
            '*{box-sizing:border-box}</style></head><body>%s</body></html>' % (bg, body))


def render(html, w, h, out, scale=2):
    """Render an HTML string at w×h CSS px to a PNG at `scale`× resolution."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
        tmp = f.name
    out = str(pathlib.Path(out).resolve())
    subprocess.run([find_chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                    f"--screenshot={out}", "--virtual-time-budget=2500", pathlib.Path(tmp).as_uri()],
                   capture_output=True, timeout=120)
    os.unlink(tmp)
    if not os.path.exists(out):
        raise SystemExit("渲染失败：" + out)
    return out


def crop_white(path, out=None, quality=92):
    """Trim white rows above/below (used for cards rendered on a white page)."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    px = im.load(); w, h = im.size
    ys = [y for y in range(h) if any(px[x, y] != (255, 255, 255) for x in range(0, w, 3))]
    im = im.crop((0, ys[0], w, ys[-1] + 1))
    out = out or path
    if str(out).lower().endswith((".jpg", ".jpeg")):
        im.save(out, quality=quality)
    else:
        im.save(out)
    return out
