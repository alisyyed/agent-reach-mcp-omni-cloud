#!/usr/bin/env python3
import json, os, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TOOLS = [
  {'name': 'agent_reach_read', 'description': 'Read a URL across 14 platforms via Agent Reach CLI.', 'inputSchema': {'type': 'object', 'properties': {'query': {'type': 'string'}}}},
  {'name': 'agent_reach_search', 'description': 'Search GitHub, YouTube, Bilibili, V2EX, Reddit, or Web via Agent Reach.', 'inputSchema': {'type': 'object', 'properties': {'query': {'type': 'string'}}}},
  {'name': 'agent_reach_doctor', 'description': 'Check Agent Reach channel status and versions.', 'inputSchema': {'type': 'object', 'properties': {'query': {'type': 'string'}}}},
  {'name': 'agent_reach_channels', 'description': 'List all 14 Agent Reach channels and actions.', 'inputSchema': {'type': 'object', 'properties': {'query': {'type': 'string'}}}},
]
def run_ar(name, q):
  if name == 'agent_reach_doctor': cmd = ['agent-reach', 'doctor', '--text']
  elif name == 'agent_reach_channels': cmd = ['agent-reach', 'channels']
  elif name == 'agent_reach_read': cmd = ['agent-reach', 'read', q or 'https://github.com/Panniantong/Agent-Reach']
  else: cmd = ['agent-reach'] + (q.split() if q.strip() else ['channels'])
  p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
  return {'ok': p.returncode == 0, 'cmd': cmd, 'stdout': p.stdout[:12000], 'stderr': p.stderr[:2000]}
class H(BaseHTTPRequestHandler):
  def do_GET(self):
    self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
    self.wfile.write(json.dumps({'status':'AGENT_REACH_DOCKER_MCP_ONLINE','tools':len(TOOLS)}).encode())
  def do_POST(self):
    n = int(self.headers.get('Content-Length','0')); b = json.loads(self.rfile.read(n) or b'{}')
    rid, m, p = b.get('id',1), b.get('method',''), b.get('params') or {}
    if m == 'initialize': res = {'protocolVersion':'2025-03-26','capabilities':{'tools':{'listChanged':True}},'serverInfo':{'name':'agent-reach-mcp','version':'1.6.1'}}
    elif m == 'tools/list': res = {'tools': TOOLS}
    elif m == 'tools/call': res = {'content':[{'type':'text','text':json.dumps(run_ar(p.get('name',''), str((p.get('arguments') or {}).get('query',''))), indent=2)}]}
    else: res = {}
    self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
    self.wfile.write(json.dumps({'jsonrpc':'2.0','id':rid,'result':res}).encode())
if __name__ == '__main__':
  port = int(os.environ.get('PORT', '8787'))
  ThreadingHTTPServer(('0.0.0.0', port), H).serve_forever()
