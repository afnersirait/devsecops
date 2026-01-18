import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console

from ..utils.logger import get_logger
from ..utils.exceptions import ScannerError

logger = get_logger(__name__)
console = Console()


class CodeScanner:
    def __init__(self, timeout: int = 600):
        self.timeout = timeout

    def scan_with_bandit(
        self, source_path: Path, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running Bandit scan on: {source_path}")
        console.print(f"[bold blue]Bandit scan:[/bold blue] {source_path}")

        try:
            cmd = ["bandit", "-r", str(source_path), "-f", "json"]

            if output_file:
                cmd.extend(["-o", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            issues = scan_results.get("results", [])
            summary = self._generate_bandit_summary(issues)

            logger.info(f"Bandit scan complete: {summary}")

            return {
                "tool": "bandit",
                "path": str(source_path),
                "issues": issues,
                "summary": summary,
            }

        except Exception as e:
            raise ScannerError(f"Bandit scan failed: {e}")

    def scan_with_semgrep(
        self, source_path: Path, config: str = "auto", output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running Semgrep scan on: {source_path}")
        console.print(f"[bold blue]Semgrep scan:[/bold blue] {source_path}")

        try:
            cmd = [
                "semgrep",
                "scan",
                "--config",
                config,
                "--json",
                str(source_path),
            ]

            if output_file:
                cmd.extend(["--output", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            findings = scan_results.get("results", [])
            summary = self._generate_semgrep_summary(findings)

            logger.info(f"Semgrep scan complete: {summary}")

            return {
                "tool": "semgrep",
                "path": str(source_path),
                "findings": findings,
                "summary": summary,
            }

        except Exception as e:
            raise ScannerError(f"Semgrep scan failed: {e}")

    def scan_dependencies(self, requirements_file: Path) -> Dict:
        logger.info(f"Scanning dependencies: {requirements_file}")

        results = {}

        try:
            safety_result = self._scan_with_safety(requirements_file)
            results["safety"] = safety_result
        except Exception as e:
            logger.error(f"Safety scan failed: {e}")
            results["safety"] = {"error": str(e)}

        try:
            pip_audit_result = self._scan_with_pip_audit(requirements_file)
            results["pip_audit"] = pip_audit_result
        except Exception as e:
            logger.error(f"Pip-audit scan failed: {e}")
            results["pip_audit"] = {"error": str(e)}

        return results

    def _scan_with_safety(self, requirements_file: Path) -> Dict:
        cmd = [
            "safety",
            "check",
            "--file",
            str(requirements_file),
            "--json",
        ]

        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=self.timeout, check=False
        )

        return json.loads(result.stdout) if result.stdout else {}

    def _scan_with_pip_audit(self, requirements_file: Path) -> Dict:
        cmd = [
            "pip-audit",
            "--requirement",
            str(requirements_file),
            "--format",
            "json",
        ]

        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=self.timeout, check=False
        )

        return json.loads(result.stdout) if result.stdout else {}

    def _generate_bandit_summary(self, issues: List[Dict]) -> Dict:
        summary = {
            "total": len(issues),
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        for issue in issues:
            severity = issue.get("issue_severity", "").lower()
            if severity in summary:
                summary[severity] += 1

        return summary

    def _generate_semgrep_summary(self, findings: List[Dict]) -> Dict:
        summary = {
            "total": len(findings),
            "error": 0,
            "warning": 0,
            "info": 0,
        }

        for finding in findings:
            severity = finding.get("extra", {}).get("severity", "").lower()
            if severity in summary:
                summary[severity] += 1

        return summary

    def comprehensive_scan(self, source_path: Path) -> Dict:
        results = {}

        try:
            results["bandit"] = self.scan_with_bandit(source_path)
        except Exception as e:
            logger.error(f"Bandit scan failed: {e}")
            results["bandit"] = {"error": str(e)}

        try:
            results["semgrep"] = self.scan_with_semgrep(source_path)
        except Exception as e:
            logger.error(f"Semgrep scan failed: {e}")
            results["semgrep"] = {"error": str(e)}

        return results
