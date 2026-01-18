#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

TRIVY_VERSION="${TRIVY_VERSION:-0.48.0}"
SONAR_SCANNER_VERSION="${SONAR_SCANNER_VERSION:-5.0.1.3006}"
VAULT_VERSION="${VAULT_VERSION:-1.15.0}"
FALCO_VERSION="${FALCO_VERSION:-0.36.2}"

echo "=== Installing DevSecOps Security Tools ==="
echo ""

install_trivy() {
    echo "Installing Trivy ${TRIVY_VERSION}..."
    if command -v trivy &> /dev/null; then
        echo "Trivy already installed: $(trivy --version)"
        return
    fi
    
    curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | \
        sh -s -- -b /usr/local/bin v${TRIVY_VERSION}
    
    echo "Trivy installed successfully"
}

install_sonar_scanner() {
    echo "Installing SonarQube Scanner ${SONAR_SCANNER_VERSION}..."
    if command -v sonar-scanner &> /dev/null; then
        echo "SonarQube Scanner already installed"
        return
    fi
    
    local os_type
    os_type="$(uname -s | tr '[:upper:]' '[:lower:]')"
    
    curl -sL "https://binaries.sonarsource.com/Distribution/sonar-scanner-cli/sonar-scanner-cli-${SONAR_SCANNER_VERSION}-${os_type}.zip" \
        -o /tmp/sonar-scanner.zip
    
    unzip -q /tmp/sonar-scanner.zip -d /opt/
    ln -sf "/opt/sonar-scanner-${SONAR_SCANNER_VERSION}-${os_type}/bin/sonar-scanner" /usr/local/bin/sonar-scanner
    rm /tmp/sonar-scanner.zip
    
    echo "SonarQube Scanner installed successfully"
}

install_vault() {
    echo "Installing HashiCorp Vault ${VAULT_VERSION}..."
    if command -v vault &> /dev/null; then
        echo "Vault already installed: $(vault version)"
        return
    fi
    
    local os_type arch_type
    os_type="$(uname -s | tr '[:upper:]' '[:lower:]')"
    arch_type="$(uname -m)"
    
    case "${arch_type}" in
        x86_64) arch_type="amd64" ;;
        aarch64|arm64) arch_type="arm64" ;;
    esac
    
    curl -sL "https://releases.hashicorp.com/vault/${VAULT_VERSION}/vault_${VAULT_VERSION}_${os_type}_${arch_type}.zip" \
        -o /tmp/vault.zip
    
    unzip -q /tmp/vault.zip -d /tmp/
    mv /tmp/vault /usr/local/bin/
    chmod +x /usr/local/bin/vault
    rm /tmp/vault.zip
    
    echo "Vault installed successfully"
}

install_gitleaks() {
    echo "Installing GitLeaks..."
    if command -v gitleaks &> /dev/null; then
        echo "GitLeaks already installed"
        return
    fi
    
    curl -sSfL https://raw.githubusercontent.com/gitleaks/gitleaks/master/scripts/install.sh | \
        sh -s -- -b /usr/local/bin
    
    echo "GitLeaks installed successfully"
}

install_tfsec() {
    echo "Installing TFSec..."
    if command -v tfsec &> /dev/null; then
        echo "TFSec already installed"
        return
    fi
    
    curl -s https://raw.githubusercontent.com/aquasecurity/tfsec/master/scripts/install_linux.sh | bash
    
    echo "TFSec installed successfully"
}

install_checkov() {
    echo "Installing Checkov..."
    if command -v checkov &> /dev/null; then
        echo "Checkov already installed"
        return
    fi
    
    pip install checkov
    
    echo "Checkov installed successfully"
}

install_opa() {
    echo "Installing Open Policy Agent..."
    if command -v opa &> /dev/null; then
        echo "OPA already installed"
        return
    fi
    
    curl -L -o /usr/local/bin/opa https://openpolicyagent.org/downloads/latest/opa_linux_amd64
    chmod +x /usr/local/bin/opa
    
    echo "OPA installed successfully"
}

install_grype() {
    echo "Installing Grype..."
    if command -v grype &> /dev/null; then
        echo "Grype already installed"
        return
    fi
    
    curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin
    
    echo "Grype installed successfully"
}

install_syft() {
    echo "Installing Syft..."
    if command -v syft &> /dev/null; then
        echo "Syft already installed"
        return
    fi
    
    curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b /usr/local/bin
    
    echo "Syft installed successfully"
}

install_cosign() {
    echo "Installing Cosign..."
    if command -v cosign &> /dev/null; then
        echo "Cosign already installed"
        return
    fi
    
    curl -sL https://github.com/sigstore/cosign/releases/latest/download/cosign-linux-amd64 \
        -o /usr/local/bin/cosign
    chmod +x /usr/local/bin/cosign
    
    echo "Cosign installed successfully"
}

install_python_tools() {
    echo "Installing Python security tools..."
    pip install --upgrade \
        safety \
        bandit \
        pip-audit \
        semgrep \
        detect-secrets
    
    echo "Python tools installed successfully"
}

verify_installations() {
    echo ""
    echo "=== Verifying Installations ==="
    echo ""
    
    local tools=("trivy" "vault" "gitleaks" "tfsec" "checkov" "opa" "grype" "syft" "cosign" "safety" "bandit" "semgrep")
    
    for tool in "${tools[@]}"; do
        if command -v "${tool}" &> /dev/null; then
            echo "✓ ${tool} is installed"
        else
            echo "✗ ${tool} is NOT installed"
        fi
    done
}

main() {
    if [[ $EUID -ne 0 ]]; then
        echo "This script requires root privileges. Please run with sudo."
        exit 1
    fi
    
    install_trivy
    install_sonar_scanner
    install_vault
    install_gitleaks
    install_tfsec
    install_checkov
    install_opa
    install_grype
    install_syft
    install_cosign
    install_python_tools
    
    verify_installations
    
    echo ""
    echo "=== Installation Complete ==="
    echo "All security tools have been installed successfully!"
}

main "$@"
