import json
import subprocess
from pathlib import Path
from typing import Dict, Optional

from rich.console import Console

from ..utils.logger import get_logger
from ..utils.exceptions import ScannerError

logger = get_logger(__name__)
console = Console()


class IaCScanner:
    def __init__(self, timeout: int = 600):
        self.timeout = timeout

    def scan_with_tfsec(
        self, terraform_path: Path, output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running TFSec scan on: {terraform_path}")
        console.print(f"[bold blue]TFSec scan:[/bold blue] {terraform_path}")

        try:
            cmd = ["tfsec", str(terraform_path), "--format", "json"]

            if output_file:
                cmd.extend(["--out", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            return {
                "tool": "tfsec",
                "path": str(terraform_path),
                "results": scan_results,
            }

        except Exception as e:
            raise ScannerError(f"TFSec scan failed: {e}")

    def scan_with_checkov(
        self, iac_path: Path, framework: str = "all", output_file: Optional[Path] = None
    ) -> Dict:
        logger.info(f"Running Checkov scan on: {iac_path}")
        console.print(f"[bold blue]Checkov scan:[/bold blue] {iac_path}")

        try:
            cmd = [
                "checkov",
                "-d",
                str(iac_path),
                "--framework",
                framework,
                "--output",
                "json",
            ]

            if output_file:
                cmd.extend(["--output-file", str(output_file)])

            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout, check=False
            )

            scan_results = json.loads(result.stdout) if result.stdout else {}

            return {
                "tool": "checkov",
                "path": str(iac_path),
                "framework": framework,
                "results": scan_results,
            }

        except Exception as e:
            raise ScannerError(f"Checkov scan failed: {e}")

    def scan_kubernetes_manifests(self, manifest_path: Path) -> Dict:
        logger.info(f"Scanning Kubernetes manifests: {manifest_path}")

        results = {}

        try:
            trivy_result = self._scan_k8s_with_trivy(manifest_path)
            results["trivy"] = trivy_result
        except Exception as e:
            logger.error(f"Trivy K8s scan failed: {e}")
            results["trivy"] = {"error": str(e)}

        try:
            checkov_result = self.scan_with_checkov(
                manifest_path, framework="kubernetes"
            )
            results["checkov"] = checkov_result
        except Exception as e:
            logger.error(f"Checkov K8s scan failed: {e}")
            results["checkov"] = {"error": str(e)}

        return results

    def _scan_k8s_with_trivy(self, manifest_path: Path) -> Dict:
        cmd = [
            "trivy",
            "config",
            "--format",
            "json",
            str(manifest_path),
        ]

        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=self.timeout, check=False
        )

        return json.loads(result.stdout) if result.stdout else {}

    def comprehensive_scan(self, iac_path: Path) -> Dict:
        results = {}

        try:
            results["tfsec"] = self.scan_with_tfsec(iac_path)
        except Exception as e:
            logger.error(f"TFSec scan failed: {e}")
            results["tfsec"] = {"error": str(e)}

        try:
            results["checkov"] = self.scan_with_checkov(iac_path)
        except Exception as e:
            logger.error(f"Checkov scan failed: {e}")
            results["checkov"] = {"error": str(e)}

        return results
