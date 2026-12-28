import http.server,os
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a): super().__init__(*a,directory='out/live')
    def translate_path(s,p):
        q=super().translate_path(p); return q if os.path.exists(q) or not os.path.exists(q+'.html') else q+'.html'
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8123),H).serve_forever()
