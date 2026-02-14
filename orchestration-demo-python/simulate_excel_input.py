import csv
import json
from pathlib import Path
from urllib import request


def csv_to_excel_json(csv_path: Path) -> dict:
    with csv_path.open('r', encoding='utf-8') as file:
        rows = list(csv.DictReader(file))
    return {'file_name': csv_path.name.replace('.csv', '.xlsx'), 'excel_rows': rows}


def send_to_gateway(payload: dict, gateway_url: str = 'http://localhost:5000') -> dict:
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(
        f'{gateway_url}/workflow/from-excel-json',
        data=data,
        headers={'Content-Type': 'application/json'},
    )
    with request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode('utf-8'))


if __name__ == '__main__':
    input_csv = Path('samples/absences_input.csv')
    payload = csv_to_excel_json(input_csv)
    result = send_to_gateway(payload)
    print(json.dumps(result, indent=2))
