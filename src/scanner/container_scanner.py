import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console

from ..utils.logger import get_logger
from ..utils.exceptions import ScannerError

logger = get_logger(__name__)
console = Console()


class ContainerScanner:
    def __init__(
        self,
        severity: str = "HIGH,CRITICAL",
        ignore_unfixed: bool = True,
        timeout: int = 600,
    ):
        self.severity = severity
        self.ignore_unfixed = ignore_unfixed
        self.timeout = timeout

    def scan_image(
        self, image_name: str, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Scanning container image: {image_name}")
        console.print(f"[bold blue]Scanning image:[/bold blue] {image_name}")

        try:
            cmd = [
                "trivy",
                "image",
                "--format",
                "json",
                "--severity",
                self.severity,
            ]

            if self.ignore_unfixed:
                cmd.append("--ignore-unfixed")

            if output_file:
                cmd.extend(["--output", str(output_file)])

            cmd.append(image_name)

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False,
            )

            if result.returncode not in [0, 1]:
                raise ScannerError(
                    f"Trivy scan failed: {result.stderr}"
                )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            vulnerabilities = self._extract_vulnerabilities(scan_results)
            summary = self._generate_summary(vulnerabilities)

            logger.info(f"Scan complete: {summary}")
            console.print(f"[bold green]Scan complete:[/bold green] {summary}")

            return {
                "image": image_name,
                "vulnerabilities": vulnerabilities,
                "summary": summary,
                "raw_results": scan_results,
            }

        except subprocess.TimeoutExpired:
            raise ScannerError(f"Scan timeout after {self.timeout} seconds")
        except json.JSONDecodeError as e:
            raise ScannerError(f"Failed to parse scan results: {e}")
        except Exception as e:
            raise ScannerError(f"Scan failed: {e}")

    def scan_dockerfile(self, dockerfile_path: Path) -> Dict:
        logger.info(f"Scanning Dockerfile: {dockerfile_path}")

        try:
            cmd = [
                "trivy",
                "config",
                "--format",
                "json",
                "--severity",
                self.severity,
                str(dockerfile_path),
            ]

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            if result.returncode not in [0, 1]:
                raise ScannerError(f"Dockerfile scan failed: {result.stderr}")

            scan_results = json.loads(result.stdout) if result.stdout else {}

            return {
                "dockerfile": str(dockerfile_path),
                "results": scan_results,
            }

        except Exception as e:
            raise ScannerError(f"Dockerfile scan failed: {e}")

    def _extract_vulnerabilities(self, scan_results: Dict) -> List[Dict]:
        vulnerabilities = []

        for result in scan_results.get("Results", []):
            for vuln in result.get("Vulnerabilities", []):
                vulnerabilities.append(
                    {
                        "id": vuln.get("VulnerabilityID"),
                        "package": vuln.get("PkgName"),
                        "version": vuln.get("InstalledVersion"),
                        "fixed_version": vuln.get("FixedVersion"),
                        "severity": vuln.get("Severity"),
                        "title": vuln.get("Title"),
                        "description": vuln.get("Description"),
                    }
                )

        return vulnerabilities

    def _generate_summary(self, vulnerabilities: List[Dict]) -> Dict:
        summary = {
            "total": len(vulnerabilities),
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        for vuln in vulnerabilities:
            severity = vuln.get("severity", "").lower()
            if severity in summary:
                summary[severity] += 1

        return summary

    def scan_multiple_images(self, images: List[str]) -> Dict[str, Dict]:
        results = {}

        for image in images:
            try:
                results[image] = self.scan_image(image)
            except ScannerError as e:
                logger.error(f"Failed to scan {image}: {e}")
                results[image] = {"error": str(e)}

        return results
