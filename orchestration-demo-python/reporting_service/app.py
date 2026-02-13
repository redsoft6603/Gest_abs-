import json
import os
from collections import defaultdict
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
            self._send(200, {'service': 'reporting', 'status': 'ok'})
            return
        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/compute-report':
            self._send(404, {'error': 'not found'})
            return

        size = int(self.headers.get('Content-Length', '0'))
        payload = json.loads(self.rfile.read(size).decode('utf-8') or '{}')
        records = payload.get('valid_records', [])

        totals = defaultdict(float)
        for row in records:
            totals[row['employee_id']] += float(row['hours_absent'])

        json_report = [
            {'employee_id': employee_id, 'total_hours_absent': total}
            for employee_id, total in sorted(totals.items())
        ]

        excel_rows = [
            {
                'employee_id': entry['employee_id'],
                'total_hours_absent': f"{entry['total_hours_absent']:.2f}",
            }
            for entry in json_report
        ]

        self._send(
            200,
            {
                'stage': 'reported',
                'json_report': json_report,
                'excel_rows': excel_rows,
            },
        )


def run():
    port = int(os.getenv('PORT', '5003'))
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()


if __name__ == '__main__':
    run()
