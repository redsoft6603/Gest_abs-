import json
import os
from datetime import datetime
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
            self._send(200, {'service': 'notification', 'status': 'ok'})
            return
        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/publish':
            self._send(404, {'error': 'not found'})
            return

        size = int(self.headers.get('Content-Length', '0'))
        payload = json.loads(self.rfile.read(size).decode('utf-8') or '{}')

        self._send(
            200,
            {
                'stage': 'published',
                'json_output': {
                    'file': f"absence_report_{datetime.utcnow().strftime('%Y%m%d')}.json",
                    'records': payload.get('json_report', []),
                },
                'excel_output': {
                    'file': f"absence_report_{datetime.utcnow().strftime('%Y%m%d')}.xlsx",
                    'rows': payload.get('excel_rows', []),
                },
                'message': 'Simulation terminée: sorties JSON et Excel générées.',
            },
        )


def run():
    port = int(os.getenv('PORT', '5004'))
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()


if __name__ == '__main__':
    run()
