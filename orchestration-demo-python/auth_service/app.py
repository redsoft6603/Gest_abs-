import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/health':
            self._send(200, {'service': 'auth', 'status': 'ok'})
            return
        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/ingest-excel':
            self._send(404, {'error': 'not found'})
            return

        size = int(self.headers.get('Content-Length', '0'))
        payload = json.loads(self.rfile.read(size).decode('utf-8') or '{}')
        rows = payload.get('excel_rows', [])

        normalized = []
        for row in rows:
            normalized.append(
                {
                    'employee_id': str(row.get('employee_id', '')).strip(),
                    'hours_absent': str(row.get('hours_absent', '0')).strip(),
                    'reason': str(row.get('reason', 'N/A')).strip(),
                    'source_format': 'excel',
                }
            )

        self._send(
            200,
            {
                'stage': 'ingested',
                'file_name': payload.get('file_name', 'unknown.xlsx'),
                'records': normalized,
                'count': len(normalized),
            },
        )


def run():
    port = int(os.getenv('PORT', '5001'))
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()


if __name__ == '__main__':
    run()
