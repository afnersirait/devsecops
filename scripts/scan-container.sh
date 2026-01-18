#!/bin/bash
set -euo pipefail

IMAGE_NAME="${1:-}"
SEVERITY="${2:-HIGH,CRITICAL}"
OUTPUT_FORMAT="${3:-json}"

if [[ -z "${IMAGE_NAME}" ]]; then
    echo "Usage: $0 <image-name> [severity] [format]"
    echo "Example: $0 nginx:latest HIGH,CRITICAL json"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPORT_DIR="${SCRIPT_DIR}/../reports"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "${REPORT_DIR}"

echo "=== Container Security Scan ==="
echo "Image: ${IMAGE_NAME}"
echo "Severity: ${SEVERITY}"
echo "Format: ${OUTPUT_FORMAT}"
echo ""

scan_with_trivy() {
    echo ">>> Scanning with Trivy..."
    
    trivy image \
        --severity "${SEVERITY}" \
        --format "${OUTPUT_FORMAT}" \
        --output "${REPORT_DIR}/trivy-$(echo "${IMAGE_NAME}" | tr ':/' '_')-${TIMESTAMP}.${OUTPUT_FORMAT}" \
        "${IMAGE_NAME}"
    
    echo "✓ Trivy scan complete"
}

scan_with_grype() {
    echo ">>> Scanning with Grype..."
    
    if command -v grype &> /dev/null; then
        grype "${IMAGE_NAME}" \
            -o json \
            --file "${REPORT_DIR}/grype-$(echo "${IMAGE_NAME}" | tr ':/' '_')-${TIMESTAMP}.json"
        
        echo "✓ Grype scan complete"
    else
        echo "⚠ Grype not installed, skipping..."
    fi
}

generate_sbom() {
    echo ">>> Generating SBOM..."
    
    if command -v syft &> /dev/null; then
        syft "${IMAGE_NAME}" \
            -o spdx-json \
            > "${REPORT_DIR}/sbom-$(echo "${IMAGE_NAME}" | tr ':/' '_')-${TIMESTAMP}.spdx.json"
        
        echo "✓ SBOM generated"
    else
        echo "⚠ Syft not installed, skipping SBOM generation..."
    fi
}

check_vulnerabilities() {
    echo ">>> Checking for critical vulnerabilities..."
    
    local report_file="${REPORT_DIR}/trivy-$(echo "${IMAGE_NAME}" | tr ':/' '_')-${TIMESTAMP}.${OUTPUT_FORMAT}"
    
    if [[ -f "${report_file}" ]] && [[ "${OUTPUT_FORMAT}" == "json" ]]; then
        local critical_count
        critical_count=$(jq '[.Results[]?.Vulnerabilities[]? | select(.Severity=="CRITICAL")] | length' "${report_file}")
        
        local high_count
        high_count=$(jq '[.Results[]?.Vulnerabilities[]? | select(.Severity=="HIGH")] | length' "${report_file}")
        
        echo ""
        echo "Summary:"
        echo "  Critical vulnerabilities: ${critical_count}"
        echo "  High vulnerabilities: ${high_count}"
        echo ""
        
        if [[ ${critical_count} -gt 0 ]]; then
            echo "❌ CRITICAL vulnerabilities found!"
            return 1
        elif [[ ${high_count} -gt 0 ]]; then
            echo "⚠ HIGH vulnerabilities found"
            return 0
        else
            echo "✓ No critical or high vulnerabilities found"
            return 0
        fi
    fi
}

main() {
    scan_with_trivy
    scan_with_grype
    generate_sbom
    check_vulnerabilities
    
    echo ""
    echo "=== Scan Complete ==="
    echo "Reports saved to: ${REPORT_DIR}"
}

main "$@"
