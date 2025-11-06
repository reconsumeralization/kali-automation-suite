# Contributing to Kali Automation Suite

Thank you for your interest in contributing to the Kali Automation Suite! This project aims to provide a secure, ethical, and effective toolkit for authorized security testing.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Security Requirements](#security-requirements)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)
- [Testing Guidelines](#testing-guidelines)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behaviors**:
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what's best for the community
- Showing empathy towards others

**Unacceptable behaviors**:
- Harassment or discriminatory language
- Trolling, insulting comments, or personal attacks
- Publishing others' private information
- Promoting illegal activities
- Any conduct that violates ethical hacking principles

### Ethical Hacking Principles

Contributors must adhere to:
- Only test systems you have authorization to test
- Report vulnerabilities responsibly
- Do no harm
- Respect privacy and confidentiality
- Follow applicable laws and regulations

**Violations**: May result in removal from the project and reporting to appropriate authorities if illegal activity is involved.

---

## How Can I Contribute?

### 1. Reporting Bugs

**Before submitting a bug report**:
- Check existing GitHub Issues to avoid duplicates
- Verify you're using the latest version
- Test with a minimal reproduction case

**How to submit**:
1. Go to GitHub Issues
2. Click "New Issue"
3. Select "Bug Report" template
4. Fill in all sections
5. Include version, OS, Python version
6. Provide minimal reproduction steps

**What to include**:
```markdown
**Bug Description**
Clear description of the bug

**Steps to Reproduce**
1. Run command: `python3 kali_automation_recon.py ...`
2. Observe error: `...`

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: [e.g., Kali Linux 2023.3]
- Python: [e.g., 3.11.2]
- Tool versions: [e.g., nmap 7.94]

**Additional Context**
Screenshots, logs, error messages
```

### 2. Suggesting Enhancements

**Feature requests are welcome!**

**Before suggesting**:
- Check if it's already proposed or implemented
- Ensure it aligns with project goals
- Consider security implications

**How to suggest**:
1. Go to GitHub Issues
2. Click "New Issue"
3. Select "Feature Request" template
4. Describe the enhancement
5. Explain use cases and benefits

**Good feature requests include**:
- Clear use case description
- Proposed implementation approach
- Security considerations
- Compatibility concerns
- Example usage

### 3. Contributing Code

**Types of contributions**:
- New tool integrations
- Bug fixes
- Performance improvements
- Documentation enhancements
- Security hardening
- Test coverage
- Code refactoring

---

## Development Setup

### Prerequisites

- **OS**: Kali Linux 2023.1+ (recommended) or Debian/Ubuntu
- **Python**: 3.9 or higher
- **Git**: Latest version
- **Security tools**: Installed and updated

### Fork and Clone

```bash
# Fork the repository on GitHub (click Fork button)

# Clone your fork
git clone https://github.com/YOUR_USERNAME/kali-automation-suite.git
cd kali-automation-suite

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/kali-automation-suite.git

# Verify remotes
git remote -v
```

### Create a Branch

```bash
# Update main branch
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/issue-number-description
```

### Development Environment

```bash
# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies (if we add any)
# pip install -r requirements-dev.txt

# Make scripts executable
chmod +x kali_automation_recon.py
chmod +x kali_automation_webapp.py
```

---

## Coding Standards

### Python Style Guide

We follow **PEP 8** with some modifications:

**Line length**: 100 characters (not 79)
**Indentation**: 4 spaces (no tabs)
**Quotes**: Double quotes for strings (unless single is more readable)
**Imports**: Organized (standard library, third-party, local)

**Example**:
```python
#!/usr/bin/env python3
"""
Module docstring describing purpose
"""

import subprocess
import sys
from pathlib import Path

class SecurityScanner:
    """Class docstring"""

    def __init__(self, target):
        """Method docstring"""
        self.target = target

    def scan(self):
        """Clear, concise method docstring"""
        result = subprocess.run(
            ["nmap", self.target],
            shell=False,  # Security: prevent injection
            capture_output=True
        )
        return result
```

### Code Quality Tools

**Before submitting, run**:
```bash
# Format code (if we add black)
# black *.py

# Lint code (if we add pylint)
# pylint *.py

# Type checking (if we add mypy)
# mypy *.py

# Security scanning
# bandit -r .
```

### Naming Conventions

- **Functions**: `lowercase_with_underscores()`
- **Classes**: `CamelCase`
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`
- **Private**: `_leading_underscore()`
- **Variables**: `descriptive_names` (no `x`, `y`, `tmp`)

### Documentation

**All functions must have docstrings**:
```python
def validate_domain(domain):
    """Validate domain name format to prevent injection attacks

    Args:
        domain (str): Domain name to validate

    Returns:
        bool: True if valid, False otherwise

    Raises:
        ValueError: If domain contains dangerous characters
    """
    # Implementation
```

**Comments**:
- Explain WHY, not WHAT (code should be self-documenting)
- Use `# SECURITY:` prefix for security-critical comments
- Use `# TODO:` for planned improvements

---

## Security Requirements

### MANDATORY Security Practices

**1. No `shell=True` with User Input**
```python
# NEVER do this
subprocess.run(f"nmap {user_input}", shell=True)  # VULNERABLE!

# ALWAYS do this
subprocess.run(["nmap", validated_input], shell=False)  # SAFE
```

**2. Input Validation**
```python
# Validate ALL user inputs
if not is_valid_domain(domain):
    raise ValueError("Invalid domain")
```

**3. No Hardcoded Credentials**
```python
# NEVER commit
API_KEY = "abc123secret"  # WRONG!

# Use environment variables
API_KEY = os.getenv("API_KEY")  # CORRECT
```

**4. Safe File Operations**
```python
# Prevent path traversal
output_path = Path(base_dir) / sanitized_filename
if not output_path.resolve().is_relative_to(base_dir.resolve()):
    raise ValueError("Path traversal attempt")
```

**5. Error Handling**
```python
# Don't leak sensitive information in errors
try:
    result = scan_target(target)
except Exception as e:
    log(f"Scan failed: {type(e).__name__}")  # Don't expose full error
    raise
```

### Security Checklist for PRs

Before submitting, verify:

- [ ] No `shell=True` with user input
- [ ] All inputs validated
- [ ] No hardcoded credentials/API keys
- [ ] No secrets in comments or strings
- [ ] File paths sanitized (no path traversal)
- [ ] Timeouts on all network operations
- [ ] Error messages don't leak sensitive data
- [ ] Authorization checks present
- [ ] Rate limiting configured
- [ ] Logging doesn't expose credentials

---

## Submitting Changes

### Pull Request Process

1. **Update Your Branch**
```bash
git fetch upstream
git rebase upstream/main
```

2. **Test Your Changes**
```bash
# Run on test targets only
python3 kali_automation_recon.py testphp.vulnweb.com /tmp/test_output

# Verify no errors
# Check output files
```

3. **Commit Your Changes**
```bash
# Stage changes
git add file1.py file2.py

# Commit with descriptive message
git commit -m "Add Fierce DNS enumeration integration

- Integrate Fierce for DNS enumeration
- Add validation for DNS responses
- Include rate limiting (10 req/sec)
- Update documentation

Closes #123"
```

**Commit message format**:
```
<type>: <short summary>

<detailed description>

<footer>
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `security`

4. **Push to Your Fork**
```bash
git push origin feature/your-feature-name
```

5. **Create Pull Request**
- Go to GitHub repository
- Click "New Pull Request"
- Select your branch
- Fill in PR template
- Link related issues
- Request review

### Pull Request Template

```markdown
## Description
Clear description of changes

## Type of Change
- [ ] Bug fix (non-breaking)
- [ ] New feature (non-breaking)
- [ ] Breaking change
- [ ] Documentation update
- [ ] Security enhancement

## Related Issues
Fixes #123
Relates to #456

## How Has This Been Tested?
- [ ] Manual testing on Kali Linux 2023.3
- [ ] Tested against testphp.vulnweb.com
- [ ] Unit tests added/updated
- [ ] Integration tests passed

## Security Checklist
- [ ] No shell=True with user input
- [ ] Input validation implemented
- [ ] No hardcoded credentials
- [ ] Authorization checks present
- [ ] Error handling implemented
- [ ] Logging secure (no credential leakage)

## Screenshots (if applicable)
[Screenshots of new features]

## Additional Context
Any other relevant information
```

### Code Review Process

**What reviewers look for**:
- Security vulnerabilities
- Code quality and style
- Test coverage
- Documentation completeness
- Breaking changes
- Performance implications

**Response time**:
- Initial review: 3-5 business days
- Follow-up reviews: 1-2 business days

**Approval requirements**:
- At least 1 maintainer approval
- All CI checks passing
- No unresolved comments

---

## Reporting Bugs

### Bug Severity Levels

**Critical**: Security vulnerability, data loss, system crash
**High**: Major functionality broken, no workaround
**Medium**: Important feature broken, workaround exists
**Low**: Minor issue, cosmetic problem

### Bug Report Template

Use the GitHub issue template and include:
- Clear title
- Steps to reproduce
- Expected vs actual behavior
- Environment details
- Error messages/logs
- Screenshots if applicable

---

## Feature Requests

### What Makes a Good Feature Request?

**Include**:
- Use case description
- Proposed solution
- Alternatives considered
- Security implications
- Backward compatibility

**Example**:
```markdown
**Feature**: Add support for Masscan integration

**Use Case**: Masscan is faster than Nmap for large IP ranges

**Proposed Implementation**:
1. Add masscan_scan() method
2. Parse masscan XML output
3. Integrate with existing port scan phase

**Security Considerations**:
- Validate IP ranges (no private IPs without flag)
- Rate limiting essential (masscan is VERY fast)
- Require explicit confirmation for large scans

**Backward Compatibility**:
- Keep Nmap as default
- Add --use-masscan flag
```

---

## Testing Guidelines

### Manual Testing Requirements

**Before submitting PR**:
1. Test on authorized targets only
2. Verify all features work
3. Check error handling
4. Test edge cases
5. Verify security controls

**Test targets** (authorized for testing):
- http://testphp.vulnweb.com (Acunetix)
- http://demo.testfire.net (IBM)
- Your own local lab environment

### Automated Testing (Future)

We plan to add:
- Unit tests (pytest)
- Integration tests
- Security tests (Bandit)
- Style tests (flake8, black)

---

## Recognition

### Contributors

All contributors will be recognized in:
- GitHub Contributors page
- CONTRIBUTORS.md file (if we create one)
- Release notes for significant contributions

### Levels of Contribution

**Code Contributors**: Submit accepted PRs
**Documentation Contributors**: Improve docs
**Security Researchers**: Report vulnerabilities
**Community Members**: Help in discussions, review PRs

---

## Getting Help

### Where to Ask Questions

**General questions**: GitHub Discussions
**Bug reports**: GitHub Issues
**Security issues**: See SECURITY.md
**Feature ideas**: GitHub Discussions or Issues

### Response Times

- **Issues**: 3-5 business days
- **PRs**: 3-5 business days for initial review
- **Discussions**: Best effort
- **Security**: 24-48 hours

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License with Security Testing Disclaimer (see LICENSE file).

---

## Thank You!

Your contributions make this project better for the entire security community. Whether you're fixing a typo, adding a feature, or improving documentation, every contribution is valued.

**Questions?** Open a GitHub Discussion or contact the maintainers.

**Happy (ethical) hacking!**
