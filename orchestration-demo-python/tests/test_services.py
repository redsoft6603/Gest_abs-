import unittest
from unittest.mock import patch

from gateway_service import app as gateway_app


class OrchestrationTest(unittest.TestCase):
    @patch('gateway_service.app._json_post')
    def test_gateway_orchestration_flow(self, mock_post):
        mock_post.side_effect = [
            {
                'stage': 'ingested',
                'records': [
                    {'employee_id': 'EMP100', 'hours_absent': '2.5', 'reason': 'medical'},
                    {'employee_id': 'USR999', 'hours_absent': '4', 'reason': 'unknown'},
                ],
            },
            {
                'stage': 'validated',
                'valid_records': [
                    {'employee_id': 'EMP100', 'hours_absent': 2.5, 'reason': 'medical'}
                ],
                'invalid_records': [
                    {
                        'employee_id': 'USR999',
                        'hours_absent': '4',
                        'reason': 'unknown',
                        'error': 'employee_id must start with EMP',
                    }
                ],
            },
            {
                'stage': 'reported',
                'json_report': [{'employee_id': 'EMP100', 'total_hours_absent': 2.5}],
                'excel_rows': [{'employee_id': 'EMP100', 'total_hours_absent': '2.50'}],
            },
            {
                'stage': 'published',
                'json_output': {'file': 'absence_report_20260101.json', 'records': []},
                'excel_output': {'file': 'absence_report_20260101.xlsx', 'rows': []},
            },
        ]

        payload = {
            'file_name': 'absences.xlsx',
            'excel_rows': [{'employee_id': 'EMP100', 'hours_absent': '2.5', 'reason': 'medical'}],
        }
        result = gateway_app.run_sequential_workflow(payload)

        self.assertEqual(result['status'], 'completed')
        self.assertEqual(
            result['sequence'], ['ingest-excel', 'validate', 'compute-report', 'publish']
        )
        self.assertEqual(result['validation']['stage'], 'validated')
        self.assertEqual(mock_post.call_count, 4)


if __name__ == '__main__':
    unittest.main()
