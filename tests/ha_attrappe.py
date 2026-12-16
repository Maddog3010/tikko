"""Nachgestelltes Home Assistant: notify-Dienste, Ereignisstrom und falscher Schlüssel."""
import json, queue, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
POST, STROEME, AUS = [], [], threading.Event()
class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def j(s, c, d):
        b = json.dumps(d).encode(); s.send_response(c); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.headers.get('Authorization') != 'Bearer geheim': return s.j(401, {})
        if s.path.startswith('/api/stream'):
            q = queue.Queue(); STROEME.append(q); s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.end_headers(); s.wfile.write(b'data: ping\n\n'); s.wfile.flush()
            while True:
                s.wfile.write(b'data: ' + json.dumps(q.get()).encode() + b'\n\n'); s.wfile.flush()
        s.j(200, [{'domain': 'light', 'services': {'turn_on': {}}}, {'domain': 'notify', 'services': {x: {} for x in ('send_message', 'persistent_notification', 'notify', 'mobile_app_iphone_papa', 'mobile_app_pixel_tim', 'mobile_app_iphone_mama')}}])
    def do_POST(s):
        d = json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        if AUS.is_set(): return s.j(500, {})
        POST.append((s.path.rsplit('/', 1)[1], d)); s.j(200, [])
def druecke(aktion):
    for q in STROEME: q.put({'event_type': 'mobile_app_notification_action', 'data': {'action': aktion}})
def start(port):
    x = ThreadingHTTPServer(('127.0.0.1', port), H); x.daemon_threads = True; threading.Thread(target=x.serve_forever, daemon=True).start()
