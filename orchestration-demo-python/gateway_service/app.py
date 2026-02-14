import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib import request

AUTH_URL = os.getenv('AUTH_URL', 'http://auth-service:5001')
ATTENDANCE_URL = os.getenv('ATTENDANCE_URL', 'http://attendance-service:5002')
REPORTING_URL = os.getenv('REPORTING_URL', 'http://reporting-service:5003')
NOTIFICATION_URL = os.getenv('NOTIFICATION_URL', 'http://notification-service:5004')


def _json_post(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    with request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode('utf-8'))


def run_sequential_workflow(excel_payload: dict) -> dict:
    step1 = _json_post(f'{AUTH_URL}/ingest-excel', excel_payload)
    step2 = _json_post(f'{ATTENDANCE_URL}/validate', {'records': step1.get('records', [])})
    step3 = _json_post(
        f'{REPORTING_URL}/compute-report', {'valid_records': step2.get('valid_records', [])}
    )
    step4 = _json_post(
        f'{NOTIFICATION_URL}/publish',
        {'json_report': step3.get('json_report', []), 'excel_rows': step3.get('excel_rows', [])},
    )

    return {
        'status': 'completed',
        'sequence': ['ingest-excel', 'validate', 'compute-report', 'publish'],
        'ingestion': step1,
        'validation': step2,
        'reporting': step3,
        'publication': step4,
    }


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
            self._send(200, {'service': 'gateway', 'status': 'ok'})
            return

        if self.path == '/demo-run':
            payload = {
                'file_name': 'demo_absences.xlsx',
                'excel_rows': [
                    {'employee_id': 'EMP100', 'hours_absent': '2.5', 'reason': 'medical'},
                    {'employee_id': 'EMP101', 'hours_absent': '1.0', 'reason': 'meeting'},
                    {'employee_id': 'USR999', 'hours_absent': '4', 'reason': 'unknown'},
                ],
            }
            self._send(200, run_sequential_workflow(payload))
            return

        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/workflow/from-excel-json':
            self._send(404, {'error': 'not found'})
            return

        size = int(self.headers.get('Content-Length', '0'))
        payload = json.loads(self.rfile.read(size).decode('utf-8') or '{}')
        self._send(200, run_sequential_workflow(payload))


def run():
    port = int(os.getenv('PORT', '5000'))
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()


if __name__ == '__main__':
    run()
