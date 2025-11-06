# Kali Automation Suite

> **Security-Hardened Automation Toolkit for Reconnaissance and Web Application Testing**

---

## WARNING: AUTHORIZED TESTING ONLY

```
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║                    ⚠️  CRITICAL WARNING  ⚠️                      ║
║                                                                  ║
║  UNAUTHORIZED ACCESS TO COMPUTER SYSTEMS IS ILLEGAL              ║
║                                                                  ║
║  This toolkit is designed for AUTHORIZED security testing only.  ║
║  Misuse may result in:                                           ║
║                                                                  ║
║  ❌ Federal criminal prosecution                                ║
║  ❌ Civil lawsuits and damages                                  ║
║  ❌ Imprisonment and heavy fines                                ║
║  ❌ Permanent criminal record                                   ║
║                                                                  ║
║  YOU MUST HAVE EXPLICIT WRITTEN AUTHORIZATION                    ║
║  BEFORE TESTING ANY SYSTEM YOU DO NOT OWN                        ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

**Legal Framework**: Computer Fraud and Abuse Act (CFAA), GDPR, local cybercrime laws

**Read**: [AUTHORIZATION_REQUIREMENTS.md](./AUTHORIZATION_REQUIREMENTS.md) before using this toolkit

---

## Overview

Kali Automation Suite is a professional security testing toolkit that automates common reconnaissance and web application testing workflows using industry-standard Kali Linux tools.

### Key Features

- **Reconnaissance Automation**: Subdomain enumeration, port scanning, web discovery
- **Web Application Testing**: Directory fuzzing, vulnerability scanning, CMS testing
- **Security Hardened**: Command injection protection, input validation
- **Authorization Verification**: Built-in authorization checks before testing
- **Comprehensive Reporting**: JSON and text reports with risk assessments
- **Rate Limited**: Conservative settings to avoid service disruption

### Tools Integrated

**Reconnaissance**: Amass, Subfinder, Nmap, WhatWeb, Nuclei, EyeWitness
**Web Testing**: Gobuster, ffuf, Nikto, Nuclei, WPScan, wafw00f, SQLMap

See [KALI_TOOLS_INVENTORY.md](./KALI_TOOLS_INVENTORY.md) for complete tool documentation.

---

## Installation

### Requirements

- **Operating System**: Kali Linux 2023.1+ (recommended) or Debian/Ubuntu
- **Python**: 3.9+
- **Permissions**: sudo access for tool installation

### Quick Install

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/kali-automation-suite.git
cd kali-automation-suite

# Verify tools are installed (Kali Linux)
./verify_tools.sh

# Or install on Debian/Ubuntu
sudo apt update
sudo apt install -y amass subfinder nmap whatweb nuclei \
                    gobuster ffuf nikto wpscan wafw00f sqlmap
```

---

## Usage

### Reconnaissance Workflow

```bash
# Basic usage
python3 kali_automation_recon.py <target_domain> <output_directory>

# Example: Bug bounty reconnaissance
python3 kali_automation_recon.py example.com ~/recon/example

# Authorization check is performed before execution
```

**What it does**:
1. Subdomain enumeration (Amass, Subfinder)
2. Port scanning (Nmap - common web ports)
3. Web technology detection (WhatWeb)
4. Basic vulnerability scanning (Nuclei)
5. Generates comprehensive JSON report

### Web Application Testing

```bash
# Basic usage
python3 kali_automation_webapp.py <target_url> <output_directory>

# Example: Web application security assessment
python3 kali_automation_webapp.py https://example.com ~/webapp/example

# Authorization check is performed before execution
```

**What it does**:
1. WAF detection (wafw00f)
2. Directory discovery (Gobuster, ffuf)
3. Web vulnerability scanning (Nikto, Nuclei)
4. CMS detection (WPScan for WordPress)
5. SQL injection testing - SAFE MODE (SQLMap)
6. Generates risk assessment report

---

## Security Features

### Authorization Verification

Both scripts include **mandatory authorization checks**:

```
Do you have authorization to test this target? (yes/no):
```

Typing anything other than "yes" will abort execution.

### Command Injection Protection

- All user input is validated
- Commands use `shell=False` (subprocess security)
- Domain/URL validation with regex
- No shell metacharacters allowed

### Rate Limiting

All tools configured with conservative settings:
- Delayed requests (100ms-2s)
- Thread limiting (10-20 threads max)
- Timeout controls
- SQLMap: `--level=1 --risk=1` (safest mode)

### Output Security

- Results isolated in timestamped directories
- No credentials in reports
- Sensitive data excluded from logs

---

## Legal & Ethical Use

### When You CAN Use This Toolkit

✅ **Your own systems and infrastructure**
✅ **Bug bounty programs** (within scope)
✅ **Penetration testing engagements** (with signed contracts)
✅ **Security research** (on your own test environments)
✅ **CTF competitions** (Capture The Flag events)
✅ **Educational labs** (TryHackMe, HackTheBox, etc.)

### When You CANNOT Use This Toolkit

❌ **Without written authorization**
❌ **On production systems** (without approval)
❌ **Out-of-scope targets** (even in bug bounties)
❌ **To cause harm or disruption**
❌ **For competitive intelligence**
❌ **On critical infrastructure**

### Required Documentation

Before testing, you MUST have:

1. **Written authorization** (email, contract, bug bounty scope)
2. **Defined scope** (IP ranges, domains, URLs)
3. **Rules of engagement** (timing, methods, contacts)
4. **Incident response plan** (if critical issue found)

See [AUTHORIZATION_REQUIREMENTS.md](./AUTHORIZATION_REQUIREMENTS.md) for details.

---

## Bug Bounty Workflow

This toolkit is designed for **responsible disclosure** via bug bounty platforms:

### Supported Platforms
- HackerOne
- Bugcrowd
- YesWeHack
- Intigriti
- Open Bug Bounty

### Pre-Testing Checklist

1. ✅ Read program policy and scope
2. ✅ Verify target is in-scope
3. ✅ Check for forbidden testing methods
4. ✅ Set up VPN/residential IP (if required)
5. ✅ Configure rate limiting
6. ✅ Prepare disclosure template

### Reporting Findings

Use findings to create professional reports:
- Clear vulnerability description
- Reproduction steps
- Impact assessment
- Remediation recommendations
- Screenshots/evidence

---

## Configuration

### API Keys (Optional)

For enhanced subdomain enumeration:

**Amass**: `~/.config/amass/config.ini`
```ini
[data_sources.AlienVault]
[data_sources.Censys]
apikey = YOUR_API_KEY
secret = YOUR_SECRET
```

**Subfinder**: `~/.config/subfinder/provider-config.yaml`
```yaml
virustotal: [YOUR_API_KEY]
shodan: [YOUR_API_KEY]
```

**WPScan**:
```bash
wpscan --api-token YOUR_TOKEN --url https://example.com
```

### Customization

Edit scripts to customize:
- Wordlists: Change `/usr/share/wordlists/dirb/common.txt`
- Nmap ports: Modify `-p` parameter
- Nuclei templates: Adjust `-t` and `-severity` flags
- Timeout values: Update `timeout` parameters

---

## Output Structure

```
output_directory/
├── 01_subdomains/
│   ├── amass.txt
│   ├── subfinder.txt
│   └── all_subdomains.txt
├── 02_port_scan/
│   ├── nmap_TIMESTAMP.xml
│   └── live_hosts.txt
├── 03_web_discovery/
│   ├── whatweb.json
│   └── urls.txt
├── 04_vuln_scan/
│   └── nuclei_results.json
├── recon_report_TIMESTAMP.json
└── summary_TIMESTAMP.txt
```

---

## Troubleshooting

### Common Issues

**"Command not found"**
```bash
# Install missing tool
sudo apt install <tool_name>

# Verify installation
which <tool_name>
```

**"Permission denied"**
```bash
# Make scripts executable
chmod +x kali_automation_*.py
```

**"Too many requests / Rate limited"**
- Increase delay values in scripts
- Reduce thread counts
- Use VPN or rotate IPs (if authorized)

**"No results found"**
- Check target is online
- Verify DNS resolution
- Review firewall rules
- Check tool output for errors

---

## Contributing

We welcome contributions! See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

**Areas for contribution**:
- Additional tool integrations
- Bug fixes and improvements
- Documentation enhancements
- Feature requests

---

## Security Vulnerability Disclosure

Found a security issue in this toolkit? Please report it responsibly.

See [VULNERABILITY_DISCLOSURE.md](./VULNERABILITY_DISCLOSURE.md) for our disclosure policy.

---

## License

MIT License with Security Disclaimer

Copyright (c) 2024 Kali Automation Suite Contributors

See [LICENSE](./LICENSE) for full terms.

**IMPORTANT DISCLAIMER**: This software is provided for legal security testing only. The authors assume no liability for misuse or damage caused by this software. Users are solely responsible for complying with applicable laws.

---

## Resources

### Documentation
- [AUTHORIZATION_REQUIREMENTS.md](./AUTHORIZATION_REQUIREMENTS.md) - Legal requirements
- [KALI_TOOLS_INVENTORY.md](./KALI_TOOLS_INVENTORY.md) - Tool documentation
- [SECURITY.md](./SECURITY.md) - Security policy
- [CONTRIBUTING.md](./CONTRIBUTING.md) - Contribution guidelines

### Learning Resources
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [Bug Bounty Platforms](https://github.com/disclose/bug-bounty-platforms)
- [TryHackMe](https://tryhackme.com)
- [HackTheBox](https://www.hackthebox.com)

### Community
- GitHub Issues: Bug reports and features
- GitHub Discussions: Questions and ideas
- Twitter: [@KaliAutomation](#) (updates)

---

## Changelog

### v1.0.0 (2024-11)
- Initial release
- Reconnaissance automation workflow
- Web application testing workflow
- 13 integrated Kali tools
- Security hardening (command injection protection)
- Authorization verification system
- Comprehensive documentation

---

## Acknowledgments

Built with industry-standard tools from:
- [Kali Linux](https://www.kali.org)
- [OWASP](https://owasp.org)
- [Project Discovery](https://projectdiscovery.io)
- The open-source security community

---

**Remember**: With great power comes great responsibility. Use this toolkit ethically and legally.

**Questions?** Open an issue or discussion on GitHub.

---

**⚠️ FINAL REMINDER: AUTHORIZED TESTING ONLY ⚠️**
