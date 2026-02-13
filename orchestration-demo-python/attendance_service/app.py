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
            self._send(200, {'service': 'attendance', 'status': 'ok'})
            return
        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/validate':
            self._send(404, {'error': 'not found'})
            return

        size = int(self.headers.get('Content-Length', '0'))
        payload = json.loads(self.rfile.read(size).decode('utf-8') or '{}')
        records = payload.get('records', [])

        valid_records = []
        invalid_records = []

        for row in records:
            employee_id = row.get('employee_id', '')
            if not employee_id.startswith('EMP'):
                invalid_records.append({**row, 'error': 'employee_id must start with EMP'})
                continue

            try:
                hours_absent = float(row.get('hours_absent', 0))
            except ValueError:
                invalid_records.append({**row, 'error': 'hours_absent must be numeric'})
                continue

            valid_records.append({**row, 'hours_absent': hours_absent})

        self._send(
            200,
            {
                'stage': 'validated',
                'valid_records': valid_records,
                'invalid_records': invalid_records,
                'valid_count': len(valid_records),
                'invalid_count': len(invalid_records),
            },
        )


def run():
    port = int(os.getenv('PORT', '5002'))
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()


if __name__ == '__main__':
    run()
