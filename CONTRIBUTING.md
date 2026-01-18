# Contributing to DevSecOps Security Automation

Thank you for your interest in contributing to the DevSecOps Security Automation project! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Process](#development-process)
- [Coding Standards](#coding-standards)
- [Testing Requirements](#testing-requirements)
- [Pull Request Process](#pull-request-process)
- [Security Vulnerability Reporting](#security-vulnerability-reporting)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of background or identity.

### Expected Behavior

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, trolling, or discriminatory comments
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

## Getting Started

### Prerequisites

Before contributing, ensure you have:

- Git installed and configured
- Docker 20.10+ and Docker Compose
- Python 3.9+ with pip
- Node.js 18+ with npm
- A GitHub account

### Setting Up Development Environment

1. **Fork the repository**
```bash
# Click the "Fork" button on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/devsecops.git
cd devsecops
```

2. **Add upstream remote**
```bash
git remote add upstream https://github.com/original/devsecops.git
```

3. **Install dependencies**
```bash
# Python dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Node.js dependencies
npm install

# Pre-commit hooks
pre-commit install
```

4. **Set up local environment**
```bash
cp .env.example .env
# Edit .env with your local configuration
```

5. **Start development services**
```bash
docker-compose -f docker-compose.dev.yml up -d
```

## Development Process

### Branching Strategy

We use Git Flow branching model:

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - New features
- `bugfix/*` - Bug fixes
- `hotfix/*` - Critical production fixes
- `release/*` - Release preparation

### Creating a Feature Branch

```bash
# Update your local repository
git checkout develop
git pull upstream develop

# Create a feature branch
git checkout -b feature/your-feature-name
```

### Making Changes

1. **Write clean, maintainable code**
   - Follow the coding standards below
   - Keep functions small and focused
   - Add comments for complex logic

2. **Write tests**
   - Unit tests for new functions
   - Integration tests for new features
   - Security tests for security-related changes

3. **Update documentation**
   - Update README.md if needed
   - Add/update docstrings
   - Update relevant docs in `/docs`

4. **Commit your changes**
```bash
# Stage your changes
git add .

# Commit with a descriptive message
git commit -m "feat: add container scanning automation"
```

### Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `security`: Security improvements

**Examples:**
```
feat(trivy): add support for custom policy files

fix(vault): resolve token renewal issue

docs(readme): update installation instructions

security(scanner): patch CVE-2024-1234
```

## Coding Standards

### Python

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints for function parameters and returns
- Maximum line length: 100 characters
- Use docstrings for all public functions and classes

```python
def scan_container(image_name: str, severity: str = "HIGH") -> dict:
    """
    Scan a container image for vulnerabilities.
    
    Args:
        image_name: Name of the container image to scan
        severity: Minimum severity level (LOW, MEDIUM, HIGH, CRITICAL)
    
    Returns:
        Dictionary containing scan results
    
    Raises:
        ScannerError: If the scan fails
    """
    pass
```

### JavaScript/TypeScript

- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use ESLint and Prettier
- Prefer `const` over `let`, avoid `var`
- Use async/await over promises

```javascript
/**
 * Scan infrastructure code for security issues
 * @param {string} directory - Directory containing IaC files
 * @param {Object} options - Scan options
 * @returns {Promise<Object>} Scan results
 */
async function scanInfrastructure(directory, options = {}) {
  // Implementation
}
```

### Shell Scripts

- Use `#!/bin/bash` shebang
- Use `set -euo pipefail` for error handling
- Quote variables: `"$variable"`
- Use meaningful variable names

```bash
#!/bin/bash
set -euo pipefail

readonly IMAGE_NAME="${1:-}"
readonly SEVERITY="${2:-HIGH}"

if [[ -z "$IMAGE_NAME" ]]; then
  echo "Error: Image name required" >&2
  exit 1
fi
```

### YAML

- Use 2 spaces for indentation
- Quote strings when necessary
- Use comments to explain complex configurations

## Testing Requirements

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_scanner.py

# Run with coverage
pytest --cov=src tests/

# Run security tests
pytest tests/security/
```

### Writing Tests

```python
import pytest
from src.scanner import ContainerScanner

class TestContainerScanner:
    def test_scan_valid_image(self):
        scanner = ContainerScanner()
        result = scanner.scan("nginx:latest")
        assert result["status"] == "success"
    
    def test_scan_invalid_image(self):
        scanner = ContainerScanner()
        with pytest.raises(ScannerError):
            scanner.scan("invalid-image:tag")
```

### Test Coverage

- Minimum coverage: 80%
- Critical security functions: 100%
- All new features must include tests

## Pull Request Process

### Before Submitting

1. **Ensure all tests pass**
```bash
pytest tests/
```

2. **Run linters**
```bash
# Python
flake8 src/
black src/
mypy src/

# JavaScript
npm run lint
npm run format
```

3. **Update documentation**
   - README.md
   - CHANGELOG.md
   - Relevant docs in `/docs`

4. **Rebase on latest develop**
```bash
git fetch upstream
git rebase upstream/develop
```

### Submitting Pull Request

1. **Push to your fork**
```bash
git push origin feature/your-feature-name
```

2. **Create Pull Request**
   - Go to GitHub and click "New Pull Request"
   - Select your feature branch
   - Fill out the PR template

3. **PR Template**
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] All tests passing

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings generated
```

### Review Process

1. **Automated Checks**
   - CI/CD pipeline must pass
   - Security scans must pass
   - Code coverage must meet threshold

2. **Code Review**
   - At least one maintainer approval required
   - Address all review comments
   - Keep discussions professional

3. **Merge**
   - Squash and merge for features
   - Rebase and merge for bug fixes
   - Delete branch after merge

## Security Vulnerability Reporting

### Reporting Process

**DO NOT** create public GitHub issues for security vulnerabilities.

1. **Email security team**
   - Send to: security@yourcompany.com
   - Include detailed description
   - Provide steps to reproduce

2. **Information to Include**
   - Vulnerability type
   - Affected components/versions
   - Potential impact
   - Suggested fix (if any)

3. **Response Timeline**
   - Initial response: 24-48 hours
   - Status update: Weekly
   - Fix timeline: Based on severity

### Severity Levels

- **Critical**: Immediate fix required (24-48 hours)
- **High**: Fix within 1 week
- **Medium**: Fix within 1 month
- **Low**: Fix in next release

## Development Guidelines

### Adding New Security Tools

1. Create tool wrapper in `src/tools/`
2. Add configuration in `config/`
3. Update pipeline in `.github/workflows/`
4. Add tests in `tests/tools/`
5. Update documentation

### Adding New Policies

1. Define policy in `policies/`
2. Add validation tests
3. Update policy documentation
4. Add examples

### Performance Considerations

- Optimize scan times
- Cache scan results when possible
- Use parallel processing for independent scans
- Monitor resource usage

## Documentation

### Documentation Standards

- Use Markdown for all documentation
- Include code examples
- Keep language clear and concise
- Update table of contents

### Documentation Structure

```
docs/
├── architecture.md      # System architecture
├── setup.md            # Detailed setup guide
├── api.md              # API documentation
├── troubleshooting.md  # Common issues
├── security.md         # Security guidelines
└── contributing.md     # This file
```

## Community

### Communication Channels

- **GitHub Discussions**: General questions and discussions
- **GitHub Issues**: Bug reports and feature requests
- **Slack**: Real-time chat (link in README)
- **Email**: security@yourcompany.com

### Getting Help

- Check existing issues and discussions
- Read the documentation
- Ask in GitHub Discussions
- Join our Slack channel

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project README

---

Thank you for contributing to DevSecOps Security Automation! 🎉
