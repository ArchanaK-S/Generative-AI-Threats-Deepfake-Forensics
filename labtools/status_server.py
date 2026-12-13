#!/usr/bin/env python3
"""Local read-only lab status endpoint for SSH tunnel demonstration."""
from http.server import BaseHTTPRequestHandler,HTTPServer
import json
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path not in ('/','/health'):
   self.send_error(404);return
  data=json.dumps({'service':'ICDFA AICS-204 Forensic Lab','mode':'isolated training','status':'ready','note':'No forensic evidence is served by this endpoint.'}).encode()
  self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
if __name__=='__main__':
 print('Status endpoint bound to 127.0.0.1:8765 - SSH tunnel required for remote view')
 HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
