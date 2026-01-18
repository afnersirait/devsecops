import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console

from ..utils.logger import get_logger
from ..utils.exceptions import ScannerError

logger = get_logger(__name__)
console = Console()


class SecretScanner:
    def __init__(self, timeout: int = 600):
        self.timeout = timeout

    def scan_with_gitleaks(
        self, source_path: Path, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running GitLeaks scan on: {source_path}")
        console.print(f"[bold blue]GitLeaks scan:[/bold blue] {source_path}")

        try:
            cmd = [
                "gitleaks",
                "detect",
                "--source",
                str(source_path),
                "--report-format",
                "json",
            ]

            if output_file:
                cmd.extend(["--report-path", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            if result.stdout:
                scan_results = json.loads(result.stdout)
            else:
                scan_results = []

            summary = self._generate_gitleaks_summary(scan_results)

            logger.info(f"GitLeaks scan complete: {summary}")

            return {
                "tool": "gitleaks",
                "path": str(source_path),
                "secrets": scan_results,
                "summary": summary,
            }

        except Exception as e:
            raise ScannerError(f"GitLeaks scan failed: {e}")

    def scan_with_detect_secrets(
        self, source_path: Path, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running detect-secrets scan on: {source_path}")
        console.print(f"[bold blue]Detect-secrets scan:[/bold blue] {source_path}")

        try:
            cmd = ["detect-secrets", "scan", str(source_path)]

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            if output_file:
                with open(output_file, "w") as f:
                    json.dump(scan_results, f, indent=2)

            secrets = scan_results.get("results", {})
            summary = self._generate_detect_secrets_summary(secrets)

            logger.info(f"Detect-secrets scan complete: {summary}")

            return {
                "tool": "detect-secrets",
                "path": str(source_path),
                "secrets": secrets,
                "summary": summary,
            }

        except Exception as e:
            raise ScannerError(f"Detect-secrets scan failed: {e}")

    def scan_with_trivy_secrets(
        self, source_path: Path, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running Trivy secret scan on: {source_path}")

        try:
            cmd = [
                "trivy",
                "fs",
                "--scanners",
                "secret",
                "--format",
                "json",
                str(source_path),
            ]

            if output_file:
                cmd.extend(["--output", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            return {
                "tool": "trivy",
                "path": str(source_path),
                "results": scan_results,
            }

        except Exception as e:
            raise ScannerError(f"Trivy secret scan failed: {e}")

    def _generate_gitleaks_summary(self, secrets: List[Dict]) -> Dict:
        return {
            "total": len(secrets),
            "unique_rules": len(set(s.get("RuleID") for s in secrets)),
        }

    def _generate_detect_secrets_summary(self, secrets: Dict) -> Dict:
        total_secrets = sum(len(findings) for findings in secrets.values())
        return {
            "total": total_secrets,
            "files_with_secrets": len(secrets),
        }

    def comprehensive_scan(self, source_path: Path) -> Dict:
        results = {}

        try:
            results["gitleaks"] = self.scan_with_gitleaks(source_path)
        except Exception as e:
            logger.error(f"GitLeaks scan failed: {e}")
            results["gitleaks"] = {"error": str(e)}

        try:
            results["detect_secrets"] = self.scan_with_detect_secrets(source_path)
        except Exception as e:
            logger.error(f"Detect-secrets scan failed: {e}")
            results["detect_secrets"] = {"error": str(e)}

        try:
            results["trivy"] = self.scan_with_trivy_secrets(source_path)
        except Exception as e:
            logger.error(f"Trivy secret scan failed: {e}")
            results["trivy"] = {"error": str(e)}

        return results
