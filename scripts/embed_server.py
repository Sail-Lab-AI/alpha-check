"""Tiny local embedding server with the OpenAI /v1/embeddings request format.

QuantaAlpha (through its RD-Agent code) embeds text for its knowledge base and expects an
OpenAI-compatible embedding endpoint; Anthropic has none, so this serves a local model.
Run with the AlphaPROBE environment:
  env/bin/python scripts/embed_server.py [port] [model_dir]
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

import torch
from sentence_transformers import SentenceTransformer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
MODEL = sys.argv[2] if len(sys.argv) > 2 else '/path/to/alpha-check/models/Qwen3-Embedding-0.6B'
model = SentenceTransformer(MODEL, device='cuda' if torch.cuda.is_available() else 'cpu', tokenizer_kwargs={"padding_side": "left"})
model.max_seq_length = 2048
lock = Lock()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
        texts = body.get('input', [])
        if isinstance(texts, str):
            texts = [texts]
        with lock:
            vecs = model.encode(texts, normalize_embeddings=True, batch_size=8).tolist()
        out = {"object": "list", "model": body.get('model', 'local'),
               "data": [{"object": "embedding", "index": i, "embedding": v} for i, v in enumerate(vecs)],
               "usage": {"prompt_tokens": 0, "total_tokens": 0}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


print(f'embedding server on 127.0.0.1:{PORT}, model {MODEL}', flush=True)
ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
