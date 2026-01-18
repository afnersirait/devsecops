#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
REPORT_DIR="${PROJECT_ROOT}/reports"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "${REPORT_DIR}"

echo "=== DevSecOps Security Scan ==="
echo "Timestamp: ${TIMESTAMP}"
echo "Project: ${PROJECT_ROOT}"
echo ""

run_secret_scan() {
    echo ">>> Running Secret Detection..."
    
    if command -v gitleaks &> /dev/null; then
        gitleaks detect \
            --source "${PROJECT_ROOT}" \
            --report-path "${REPORT_DIR}/gitleaks-${TIMESTAMP}.json" \
            --report-format json \
            --verbose || echo "Secrets detected!"
    fi
    
    if command -v detect-secrets &> /dev/null; then
        detect-secrets scan "${PROJECT_ROOT}" \
            > "${REPORT_DIR}/detect-secrets-${TIMESTAMP}.json" || true
    fi
    
    echo "✓ Secret scan complete"
}

run_dependency_scan() {
    echo ">>> Running Dependency Vulnerability Scan..."
    
    if [[ -f "${PROJECT_ROOT}/requirements.txt" ]]; then
        if command -v safety &> /dev/null; then
            safety check \
                --file "${PROJECT_ROOT}/requirements.txt" \
                --json \
                --output "${REPORT_DIR}/safety-${TIMESTAMP}.json" || true
        fi
        
        if command -v pip-audit &> /dev/null; then
            pip-audit \
                --requirement "${PROJECT_ROOT}/requirements.txt" \
                --format json \
                --output "${REPORT_DIR}/pip-audit-${TIMESTAMP}.json" || true
        fi
    fi
    
    echo "✓ Dependency scan complete"
}

run_sast_scan() {
    echo ">>> Running Static Application Security Testing..."
    
    if command -v bandit &> /dev/null && [[ -d "${PROJECT_ROOT}/src" ]]; then
        bandit -r "${PROJECT_ROOT}/src" \
            -f json \
            -o "${REPORT_DIR}/bandit-${TIMESTAMP}.json" || true
    fi
    
    if command -v semgrep &> /dev/null; then
        semgrep scan \
            --config=auto \
            --json \
            --output="${REPORT_DIR}/semgrep-${TIMESTAMP}.json" \
            "${PROJECT_ROOT}" || true
    fi
    
    echo "✓ SAST scan complete"
}

run_container_scan() {
    echo ">>> Running Container Security Scan..."
    
    if command -v trivy &> /dev/null; then
        local images
        images=$(docker images --format "{{.Repository}}:{{.Tag}}" | grep -v "<none>" || true)
        
        if [[ -n "${images}" ]]; then
            while IFS= read -r image; do
                echo "Scanning image: ${image}"
                trivy image \
                    --severity HIGH,CRITICAL \
                    --format json \
                    --output "${REPORT_DIR}/trivy-$(echo "${image}" | tr ':/' '_')-${TIMESTAMP}.json" \
                    "${image}" || true
            done <<< "${images}"
        fi
        
        if [[ -f "${PROJECT_ROOT}/docker/Dockerfile.scanner" ]]; then
            trivy config \
                --severity HIGH,CRITICAL \
                --format json \
                --output "${REPORT_DIR}/trivy-dockerfile-${TIMESTAMP}.json" \
                "${PROJECT_ROOT}/docker" || true
        fi
    fi
    
    echo "✓ Container scan complete"
}

run_iac_scan() {
    echo ">>> Running Infrastructure as Code Scan..."
    
    if command -v tfsec &> /dev/null && [[ -d "${PROJECT_ROOT}/terraform" ]]; then
        tfsec "${PROJECT_ROOT}/terraform" \
            --format json \
            --out "${REPORT_DIR}/tfsec-${TIMESTAMP}.json" || true
    fi
    
    if command -v checkov &> /dev/null; then
        checkov -d "${PROJECT_ROOT}" \
            --framework terraform kubernetes dockerfile \
            --output json \
            --output-file "${REPORT_DIR}/checkov-${TIMESTAMP}.json" || true
    fi
    
    echo "✓ IaC scan complete"
}

run_compliance_scan() {
    echo ">>> Running Compliance Checks..."
    
    if command -v opa &> /dev/null && [[ -d "${PROJECT_ROOT}/policies" ]]; then
        opa test "${PROJECT_ROOT}/policies" -v \
            > "${REPORT_DIR}/opa-test-${TIMESTAMP}.txt" || true
    fi
    
    if command -v docker &> /dev/null; then
        docker run --rm --net host --pid host --userns host --cap-add audit_control \
            -v /var/lib:/var/lib \
            -v /var/run/docker.sock:/var/run/docker.sock \
            -v /usr/lib/systemd:/usr/lib/systemd \
            -v /etc:/etc \
            aquasec/docker-bench:latest \
            > "${REPORT_DIR}/cis-benchmark-${TIMESTAMP}.txt" 2>&1 || true
    fi
    
    echo "✓ Compliance scan complete"
}

generate_sbom() {
    echo ">>> Generating Software Bill of Materials..."
    
    if command -v syft &> /dev/null; then
        syft "${PROJECT_ROOT}" \
            -o spdx-json \
            > "${REPORT_DIR}/sbom-${TIMESTAMP}.spdx.json" || true
        
        syft "${PROJECT_ROOT}" \
            -o cyclonedx-json \
            > "${REPORT_DIR}/sbom-${TIMESTAMP}.cyclonedx.json" || true
    fi
    
    echo "✓ SBOM generation complete"
}

generate_summary() {
    echo ">>> Generating Summary Report..."
    
    cat > "${REPORT_DIR}/summary-${TIMESTAMP}.txt" <<EOF
DevSecOps Security Scan Summary
================================
Timestamp: ${TIMESTAMP}
Project: ${PROJECT_ROOT}

Scan Results:
- Secret Detection: ${REPORT_DIR}/gitleaks-${TIMESTAMP}.json
- Dependency Scan: ${REPORT_DIR}/safety-${TIMESTAMP}.json
- SAST Scan: ${REPORT_DIR}/bandit-${TIMESTAMP}.json
- Container Scan: ${REPORT_DIR}/trivy-*-${TIMESTAMP}.json
- IaC Scan: ${REPORT_DIR}/tfsec-${TIMESTAMP}.json
- Compliance: ${REPORT_DIR}/cis-benchmark-${TIMESTAMP}.txt
- SBOM: ${REPORT_DIR}/sbom-${TIMESTAMP}.spdx.json

All reports saved to: ${REPORT_DIR}
EOF
    
    cat "${REPORT_DIR}/summary-${TIMESTAMP}.txt"
}

cleanup_old_reports() {
    echo ">>> Cleaning up old reports (keeping last 10)..."
    
    find "${REPORT_DIR}" -type f -name "*.json" -o -name "*.txt" | \
        sort -r | tail -n +100 | xargs -r rm -f
    
    echo "✓ Cleanup complete"
}

main() {
    echo "Starting comprehensive security scan..."
    echo ""
    
    run_secret_scan
    run_dependency_scan
    run_sast_scan
    run_container_scan
    run_iac_scan
    run_compliance_scan
    generate_sbom
    generate_summary
    cleanup_old_reports
    
    echo ""
    echo "=== Security Scan Complete ==="
    echo "Reports saved to: ${REPORT_DIR}"
    echo ""
}

main "$@"
