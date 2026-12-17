"""Read-only, local, no external URLs loaded. Manifests and run JSON are source of truth."""
import argparse,json,html
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse,unquote,quote
ROOT=Path(__file__).resolve().parents[2]
def safe_path(rel):
    p=(ROOT/rel).resolve()
    if not p.is_relative_to(ROOT): raise ValueError("unsafe path")
    return p
def link(rel,title):
    safe_path(rel)
    return f'<a href="/files/{quote(rel)}">{html.escape(title)}</a>'
def page():
    cards=[]
    for f in sorted((ROOT/"REVIEW").glob("*/review_manifest.json")):
        m=json.loads(f.read_text())
        entries=[]
        for a in m["artifacts"]:
            entries.append("<li>"+link(a["path"],a["title"])+" · "+html.escape(a["verification_status"])+"</li>")
        cards.append("<section><h2>"+html.escape(m["title"])+"</h2><p class=status>"+html.escape(m["status"])+"</p><p>"+html.escape(m["summary"])+"</p><p>"+link(m["review_index"],"INDEX")+"</p><ul>"+"".join(entries)+"</ul><p>"+html.escape(" / ".join(m["known_gaps"]))+"</p></section>")
    runs=[]
    for p in sorted((ROOT/"results").glob("*/run.json")):
        r=json.loads(p.read_text())
        for a in r["records"]:
            met=a.get("metrics") or {}
            runs.append("<tr>"+"".join("<td>"+html.escape(str(v))+"</td>" for v in [p.parent.name,a["method"],a["fit_count"],met.get("mape"),a.get("test_loss"),a["uncertainty"]["rank"]])+"</tr>")
    return """<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content='width=device-width, initial-scale=1'><title>geofactor_abc REVIEW</title><style>
body{font:16px/1.65 system-ui,sans-serif;color:#172a3a;background:#f3f6f9;margin:0}main{max-width:1000px;margin:auto;padding:32px}h1{font-size:32px;line-height:1.2}section{background:white;border:1px solid #d9e2e9;border-radius:14px;padding:20px;margin:16px 0}a{color:#175c93}.status{color:#17684c;font-weight:700}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}small{color:#64748b}
</style><main><h1>geofactor_abc · 科研检查入口</h1><p>只读 · 已核验的项目材料与真实 run；未验证项保留。重新加载页面即重新扫描 manifest。</p><section><h2>合成 P0 原始记录</h2><p><strong>仅为软件验证，不是论文 benchmark。</strong> MAPE 是匹配物体相对误差；test loss 是白化 Huber 均值。</p><table><thead><tr><th>run</th><th>方法</th><th>fit factors</th><th>MAPE</th><th>test loss</th><th>rank</th></tr></thead><tbody>"""+ "".join(runs)+"</tbody></table></section>"+"".join(cards)+"<small>Source: REVIEW manifests and results/*/run.json. No training or data writes.</small></main></html>"
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=unquote(urlparse(self.path).path)
        if path=="/":
            b=page().encode()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(b))); self.end_headers();self.wfile.write(b);return
        if not path.startswith("/files/"):
            self.send_error(404);return
        try: p=safe_path(path[7:])
        except ValueError: self.send_error(403);return
        if not p.is_file(): self.send_error(404);return
        b=p.read_bytes(); self.send_response(200)
        ct="text/plain; charset=utf-8" if p.suffix not in (".png",".jpg") else ("image/png" if p.suffix==".png" else "image/jpeg")
        self.send_header("Content-Type",ct);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--port",type=int,default=8765); args=a.parse_args()
    print(f"Local read-only dashboard: http://127.0.0.1:{args.port}/\nProject: {ROOT}\nCtrl+C to stop. Refresh to rescan.",flush=True)
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
