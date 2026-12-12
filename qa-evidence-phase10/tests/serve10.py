import http.server,os,sys,json,urllib.parse
ROOT='/private/tmp/claude-501/s/114199758382/scratchpad/site'
OUT='/private/tmp/claude-501/s/114199758382/scratchpad/qa/results10'
os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def end_headers(s):
        s.send_header('Cache-Control','no-store');super().end_headers()
    def do_POST(s):
        q=urllib.parse.urlparse(s.path);name=urllib.parse.parse_qs(q.query).get('name',['out'])[0]
        name=''.join(ch for ch in name if ch.isalnum() or ch in '-_.')[:80] or 'out'
        n=int(s.headers.get('Content-Length','0'));b=s.rfile.read(n)
        open(os.path.join(OUT,name),'wb').write(b)
        s.send_response(200);s.send_header('Content-Type','text/plain');s.end_headers();s.wfile.write(b'saved')
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8791),H).serve_forever()
