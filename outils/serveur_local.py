# Petit serveur de test : applique site/_redirects puis sert /page depuis page.html (comme Netlify)
import http.server, os, sys
ROOT = sys.argv[1]; R = {}
for l in open(os.path.join(ROOT, '_redirects'), encoding='utf-8'):
    p = l.split()
    if p and not p[0].startswith('#'): R[p[0]] = p[1]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def do_GET(s):
        path = s.path.split('?')[0]
        if path in R:
            s.send_response(301); s.send_header('Location', R[path]); s.end_headers(); return
        if '.' not in os.path.basename(path) and path != '/' and os.path.exists(os.path.join(ROOT, path.lstrip('/') + '.html')):
            s.path = path + '.html'
        super().do_GET()
http.server.ThreadingHTTPServer(('127.0.0.1', 8791), H).serve_forever()
