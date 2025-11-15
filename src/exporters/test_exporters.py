"""
Unit tests for DCF exporters.

This module contains tests for the Google Sheets, Excel, and HTML exporters.
"""

import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Import exporters
from excel import ExcelExporter
from html import HTMLReportGenerator


class TestExcelExporter(unittest.TestCase):
    """Test cases for ExcelExporter."""

    def setUp(self):
        """Set up test fixtures."""
        self.exporter = ExcelExporter()
        self.temp_dir = tempfile.mkdtemp()

        self.financials = {
            'company_name': 'Test Company',
            'ticker': 'TEST',
            'currency': 'USD',
            'current_price': 100.00,
            'shares_outstanding': 1_000_000,
            'total_debt': 5_000_000,
            'cash': 2_000_000,
            'revenue_growth_rate': 0.10,
            'ebitda_margin': 0.25,
            'capex_pct_revenue': 0.03,
            'nwc_pct_revenue': 0.05,
            'historical_revenue': [
                {'year': 2022, 'revenue': 10_000_000},
                {'year': 2023, 'revenue': 11_000_000},
            ]
        }

        self.valuation = {
            'wacc': 0.10,
            'terminal_growth_rate': 0.025,
            'tax_rate': 0.21,
            'projection_years': 5,
            'cost_of_equity': 0.12,
            'cost_of_debt': 0.05,
            'equity_weight': 0.70,
            'debt_weight': 0.30,
            'enterprise_value': 50_000_000,
            'equity_value': 47_000_000,
            'value_per_share': 47.00,
        }

    def tearDown(self):
        """Clean up test files."""
        # Clean up temp directory
        for file in Path(self.temp_dir).glob('*'):
            file.unlink()
        Path(self.temp_dir).rmdir()

    def test_initialization(self):
        """Test that ExcelExporter initializes correctly."""
        self.assertIsInstance(self.exporter, ExcelExporter)

    def test_create_dcf_workbook(self):
        """Test creating a DCF workbook."""
        filename = os.path.join(self.temp_dir, 'test_dcf.xlsx')

        output_path = self.exporter.create_dcf_workbook(
            financials=self.financials,
            valuation=self.valuation,
            filename=filename
        )

        # Check that file was created
        self.assertTrue(os.path.exists(output_path))
        self.assertEqual(output_path, str(Path(filename).resolve()))

        # Check file size is reasonable
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 1000)  # At least 1KB

    def test_create_workbook_with_invalid_path(self):
        """Test creating workbook with invalid path."""
        invalid_path = '/invalid/path/that/does/not/exist/file.xlsx'

        with self.assertRaises(IOError):
            self.exporter.create_dcf_workbook(
                financials=self.financials,
                valuation=self.valuation,
                filename=invalid_path
            )

    def test_workbook_with_missing_data(self):
        """Test creating workbook with minimal data."""
        minimal_financials = {
            'company_name': 'Minimal Co',
            'ticker': 'MIN',
        }
        minimal_valuation = {
            'wacc': 0.10,
        }

        filename = os.path.join(self.temp_dir, 'minimal.xlsx')

        # Should still create a file with defaults
        output_path = self.exporter.create_dcf_workbook(
            financials=minimal_financials,
            valuation=minimal_valuation,
            filename=filename
        )

        self.assertTrue(os.path.exists(output_path))


class TestHTMLReportGenerator(unittest.TestCase):
    """Test cases for HTMLReportGenerator."""

    def setUp(self):
        """Set up test fixtures."""
        self.generator = HTMLReportGenerator()
        self.temp_dir = tempfile.mkdtemp()

        self.financials = {
            'company_name': 'Test Company',
            'ticker': 'TEST',
            'currency': 'USD',
            'current_price': 100.00,
            'shares_outstanding': 1_000_000,
            'total_debt': 5_000_000,
            'cash': 2_000_000,
            'revenue_growth_rate': 0.10,
            'ebitda_margin': 0.25,
            'capex_pct_revenue': 0.03,
            'nwc_pct_revenue': 0.05,
            'historical_revenue': [
                {'year': 2022, 'revenue': 10_000_000},
                {'year': 2023, 'revenue': 11_000_000},
            ]
        }

        self.valuation = {
            'wacc': 0.10,
            'terminal_growth_rate': 0.025,
            'tax_rate': 0.21,
            'projection_years': 5,
            'cost_of_equity': 0.12,
            'cost_of_debt': 0.05,
            'equity_weight': 0.70,
            'debt_weight': 0.30,
            'enterprise_value': 50_000_000,
            'equity_value': 47_000_000,
            'value_per_share': 47.00,
        }

    def tearDown(self):
        """Clean up test files."""
        for file in Path(self.temp_dir).glob('*'):
            file.unlink()
        Path(self.temp_dir).rmdir()

    def test_initialization(self):
        """Test that HTMLReportGenerator initializes correctly."""
        self.assertIsInstance(self.generator, HTMLReportGenerator)

    def test_generate_report(self):
        """Test generating an HTML report."""
        filename = os.path.join(self.temp_dir, 'test_report.html')

        output_path = self.generator.generate_report(
            financials=self.financials,
            valuation=self.valuation,
            output_path=filename
        )

        # Check that file was created
        self.assertTrue(os.path.exists(output_path))
        self.assertEqual(output_path, str(Path(filename).resolve()))

        # Check file size is reasonable
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 5000)  # At least 5KB for HTML with CSS

        # Read and check content
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check for key elements
        self.assertIn('<!DOCTYPE html>', content)
        self.assertIn('DCF Analysis', content)
        self.assertIn('Test Company', content)
        self.assertIn('TEST', content)
        self.assertIn('Executive Summary', content)
        self.assertIn('WACC Calculation', content)
        self.assertIn('Sensitivity Analysis', content)

    def test_generate_report_creates_directory(self):
        """Test that report generator creates parent directories."""
        nested_path = os.path.join(self.temp_dir, 'nested', 'dir', 'report.html')

        output_path = self.generator.generate_report(
            financials=self.financials,
            valuation=self.valuation,
            output_path=nested_path
        )

        self.assertTrue(os.path.exists(output_path))
        self.assertTrue(os.path.exists(os.path.dirname(output_path)))

    def test_format_currency(self):
        """Test currency formatting."""
        # Test billions
        formatted = self.generator._format_currency(5_000_000_000, 'USD')
        self.assertIn('5.00B', formatted)

        # Test millions
        formatted = self.generator._format_currency(5_000_000, 'USD')
        self.assertIn('5.00M', formatted)

        # Test thousands
        formatted = self.generator._format_currency(5_000, 'USD')
        self.assertIn('5.00K', formatted)

        # Test small numbers
        formatted = self.generator._format_currency(50, 'USD')
        self.assertIn('50.00', formatted)

    def test_html_has_css_and_js(self):
        """Test that generated HTML includes CSS and JavaScript."""
        filename = os.path.join(self.temp_dir, 'test_styles.html')

        output_path = self.generator.generate_report(
            financials=self.financials,
            valuation=self.valuation,
            output_path=filename
        )

        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check for CSS
        self.assertIn('<style>', content)
        self.assertIn('</style>', content)
        self.assertIn('font-family', content)
        self.assertIn('background', content)

        # Check for JavaScript
        self.assertIn('<script>', content)
        self.assertIn('</script>', content)

    def test_sensitivity_table_generation(self):
        """Test that sensitivity analysis table is generated."""
        filename = os.path.join(self.temp_dir, 'sensitivity.html')

        output_path = self.generator.generate_report(
            financials=self.financials,
            valuation=self.valuation,
            output_path=filename
        )

        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check for sensitivity analysis section
        self.assertIn('Sensitivity Analysis', content)
        self.assertIn('sensitivity-table', content)
        self.assertIn('WACC / Terminal Growth', content)


class TestGoogleSheetsExporter(unittest.TestCase):
    """Test cases for GoogleSheetsExporter."""

    @patch('google_sheets.GOOGLE_SHEETS_AVAILABLE', True)
    @patch('google_sheets.build')
    def test_initialization_with_valid_credentials(self, mock_build):
        """Test initialization with valid credentials."""
        from google_sheets import GoogleSheetsExporter

        mock_credentials = Mock()
        mock_build.return_value = Mock()

        exporter = GoogleSheetsExporter(mock_credentials)

        self.assertIsNotNone(exporter)
        self.assertEqual(exporter.credentials, mock_credentials)
        mock_build.assert_called_once()

    def test_initialization_without_credentials(self):
        """Test that initialization fails without credentials."""
        from google_sheets import GoogleSheetsExporter

        with self.assertRaises(ValueError):
            GoogleSheetsExporter(None)

    @patch('google_sheets.GOOGLE_SHEETS_AVAILABLE', True)
    @patch('google_sheets.build')
    def test_create_dcf_sheet(self, mock_build):
        """Test creating a DCF sheet."""
        from google_sheets import GoogleSheetsExporter

        # Mock the Google Sheets API
        mock_service = MagicMock()
        mock_build.return_value = mock_service

        # Mock spreadsheet creation
        mock_service.spreadsheets().create().execute.return_value = {
            'spreadsheetId': 'test_id_123'
        }

        # Mock update operations
        mock_service.spreadsheets().values().update().execute.return_value = {}
        mock_service.spreadsheets().batchUpdate().execute.return_value = {}

        mock_credentials = Mock()
        exporter = GoogleSheetsExporter(mock_credentials)

        financials = {
            'company_name': 'Test Co',
            'ticker': 'TEST',
            'historical_revenue': [],
        }
        valuation = {
            'wacc': 0.10,
            'projection_years': 5,
        }

        spreadsheet_id = exporter.create_dcf_sheet(financials, valuation)

        self.assertEqual(spreadsheet_id, 'test_id_123')

    @patch('google_sheets.GOOGLE_SHEETS_AVAILABLE', True)
    @patch('google_sheets.build')
    def test_get_sheet_url(self, mock_build):
        """Test getting sheet URL."""
        from google_sheets import GoogleSheetsExporter

        mock_service = MagicMock()
        mock_build.return_value = mock_service

        mock_credentials = Mock()
        exporter = GoogleSheetsExporter(mock_credentials)

        url = exporter.get_sheet_url('test_id_123')

        self.assertEqual(url, 'https://docs.google.com/spreadsheets/d/test_id_123/edit')


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestExcelExporter))
    suite.addTests(loader.loadTestsFromTestCase(TestHTMLReportGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestGoogleSheetsExporter))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
