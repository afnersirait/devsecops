import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from src.scanner.container_scanner import ContainerScanner
from src.utils.exceptions import ScannerError


class TestContainerScanner:
    @pytest.fixture
    def scanner(self):
        return ContainerScanner(severity="HIGH,CRITICAL", ignore_unfixed=True)

    @pytest.fixture
    def mock_scan_result(self):
        return {
            "Results": [
                {
                    "Vulnerabilities": [
                        {
                            "VulnerabilityID": "CVE-2023-1234",
                            "PkgName": "openssl",
                            "InstalledVersion": "1.0.0",
                            "FixedVersion": "1.0.1",
                            "Severity": "HIGH",
                            "Title": "Test vulnerability",
                            "Description": "Test description",
                        }
                    ]
                }
            ]
        }

    def test_scanner_initialization(self, scanner):
        assert scanner.severity == "HIGH,CRITICAL"
        assert scanner.ignore_unfixed is True
        assert scanner.timeout == 600

    @patch("subprocess.run")
    def test_scan_image_success(self, mock_run, scanner, mock_scan_result):
        mock_run.return_value = Mock(
            returncode=0,
            stdout='{"Results": []}',
            stderr="",
        )

        result = scanner.scan_image("nginx:latest")

        assert result["image"] == "nginx:latest"
        assert "vulnerabilities" in result
        assert "summary" in result

    @patch("subprocess.run")
    def test_scan_image_with_vulnerabilities(self, mock_run, scanner, mock_scan_result):
        import json

        mock_run.return_value = Mock(
            returncode=0,
            stdout=json.dumps(mock_scan_result),
            stderr="",
        )

        result = scanner.scan_image("nginx:latest")

        assert len(result["vulnerabilities"]) == 1
        assert result["vulnerabilities"][0]["id"] == "CVE-2023-1234"
        assert result["summary"]["high"] == 1

    @patch("subprocess.run")
    def test_scan_image_timeout(self, mock_run, scanner):
        import subprocess

        mock_run.side_effect = subprocess.TimeoutExpired("trivy", 600)

        with pytest.raises(ScannerError, match="Scan timeout"):
            scanner.scan_image("nginx:latest")

    @patch("subprocess.run")
    def test_scan_dockerfile(self, mock_run, scanner):
        mock_run.return_value = Mock(
            returncode=0,
            stdout='{"Results": []}',
            stderr="",
        )

        result = scanner.scan_dockerfile(Path("Dockerfile"))

        assert "dockerfile" in result
        assert "results" in result

    def test_extract_vulnerabilities(self, scanner, mock_scan_result):
        vulns = scanner._extract_vulnerabilities(mock_scan_result)

        assert len(vulns) == 1
        assert vulns[0]["id"] == "CVE-2023-1234"
        assert vulns[0]["package"] == "openssl"

    def test_generate_summary(self, scanner):
        vulnerabilities = [
            {"severity": "CRITICAL"},
            {"severity": "HIGH"},
            {"severity": "HIGH"},
            {"severity": "MEDIUM"},
        ]

        summary = scanner._generate_summary(vulnerabilities)

        assert summary["total"] == 4
        assert summary["critical"] == 1
        assert summary["high"] == 2
        assert summary["medium"] == 1

    @patch("subprocess.run")
    def test_scan_multiple_images(self, mock_run, scanner):
        mock_run.return_value = Mock(
            returncode=0,
            stdout='{"Results": []}',
            stderr="",
        )

        images = ["nginx:latest", "alpine:latest"]
        results = scanner.scan_multiple_images(images)

        assert len(results) == 2
        assert "nginx:latest" in results
        assert "alpine:latest" in results
