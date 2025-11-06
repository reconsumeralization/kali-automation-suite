# Kali Linux Tools Inventory

## Tools Integrated in This Suite

This automation suite integrates the following security testing tools commonly found in Kali Linux:

---

## Reconnaissance Tools

### 1. **Amass**
- **Purpose**: Subdomain enumeration and external asset discovery
- **Usage**: Passive and active DNS enumeration
- **Website**: https://github.com/OWASP/Amass
- **Installation**: `sudo apt install amass`
- **Key Features**:
  - OSINT data collection
  - DNS enumeration
  - API integration (VirusTotal, etc.)
  - Network mapping

### 2. **Subfinder**
- **Purpose**: Subdomain discovery using passive sources
- **Usage**: Fast passive subdomain enumeration
- **Website**: https://github.com/projectdiscovery/subfinder
- **Installation**: `sudo apt install subfinder`
- **Key Features**:
  - Multiple API sources
  - High-speed enumeration
  - JSON output support

### 3. **Sublist3r**
- **Purpose**: Subdomain enumeration tool
- **Usage**: Enumerate subdomains using OSINT
- **Website**: https://github.com/aboul3la/Sublist3r
- **Installation**: `sudo apt install sublist3r`
- **Key Features**:
  - Search engine enumeration
  - Brute force capabilities
  - Integration with Subbrute

### 4. **Nmap**
- **Purpose**: Network discovery and security auditing
- **Usage**: Port scanning, service detection, OS detection
- **Website**: https://nmap.org
- **Installation**: `sudo apt install nmap`
- **Key Features**:
  - TCP/UDP port scanning
  - Service version detection
  - NSE scripting engine
  - Multiple output formats

### 5. **EyeWitness**
- **Purpose**: Web application screenshot tool
- **Usage**: Captures screenshots of websites
- **Website**: https://github.com/FortyNorthSecurity/EyeWitness
- **Installation**: `sudo apt install eyewitness`
- **Key Features**:
  - Automated screenshots
  - HTTP header capture
  - SSL certificate analysis
  - Report generation

### 6. **WhatWeb**
- **Purpose**: Web technology identification
- **Usage**: Identifies CMS, frameworks, web servers
- **Website**: https://github.com/urbanadventurer/WhatWeb
- **Installation**: `sudo apt install whatweb`
- **Key Features**:
  - 1800+ plugins
  - Passive/aggressive modes
  - JSON output
  - Technology fingerprinting

---

## Web Application Testing Tools

### 7. **Gobuster**
- **Purpose**: Directory/file brute-forcing
- **Usage**: URI discovery in web applications
- **Website**: https://github.com/OJ/gobuster
- **Installation**: `sudo apt install gobuster`
- **Key Features**:
  - DNS subdomain brute-forcing
  - Directory enumeration
  - Virtual host discovery
  - Multi-threaded

### 8. **ffuf**
- **Purpose**: Fast web fuzzer
- **Usage**: Content discovery and parameter fuzzing
- **Website**: https://github.com/ffuf/ffuf
- **Installation**: `sudo apt install ffuf`
- **Key Features**:
  - High-speed fuzzing
  - Custom wordlists
  - Recursive fuzzing
  - JSON output

### 9. **Nikto**
- **Purpose**: Web server scanner
- **Usage**: Identifies web server vulnerabilities
- **Website**: https://github.com/sullo/nikto
- **Installation**: `sudo apt install nikto`
- **Key Features**:
  - 6700+ potential vulnerabilities
  - SSL support
  - Proxy support
  - Anti-IDS evasion

### 10. **Nuclei**
- **Purpose**: Template-based vulnerability scanner
- **Usage**: Fast vulnerability detection using templates
- **Website**: https://github.com/projectdiscovery/nuclei
- **Installation**: `sudo apt install nuclei`
- **Key Features**:
  - 4000+ templates
  - Custom template creation
  - CVE scanning
  - Rate limiting
  - Severity classification

### 11. **WPScan**
- **Purpose**: WordPress vulnerability scanner
- **Usage**: WordPress security assessment
- **Website**: https://github.com/wpscanteam/wpscan
- **Installation**: `sudo apt install wpscan`
- **Key Features**:
  - Plugin/theme enumeration
  - User enumeration
  - Vulnerability database
  - API token integration

### 12. **wafw00f**
- **Purpose**: Web Application Firewall detection
- **Usage**: Identifies WAF presence
- **Website**: https://github.com/EnableSecurity/wafw00f
- **Installation**: `sudo apt install wafw00f`
- **Key Features**:
  - 50+ WAF signatures
  - Passive detection
  - Proxy support

### 13. **SQLMap**
- **Purpose**: SQL injection testing
- **Usage**: Automated SQL injection and database takeover
- **Website**: https://sqlmap.org
- **Installation**: `sudo apt install sqlmap`
- **Key Features**:
  - Database enumeration
  - Data extraction
  - File system access
  - Multiple DBMS support
  - Risk/level configuration

---

## Wordlists

### Common Wordlists Used
- `/usr/share/wordlists/dirb/common.txt` - Directory brute-forcing
- `/usr/share/wordlists/rockyou.txt` - Password attacks
- `/usr/share/seclists/` - Comprehensive security testing lists

---

## Tool Categories Summary

| Category | Tools | Count |
|----------|-------|-------|
| Subdomain Enumeration | Amass, Subfinder, Sublist3r | 3 |
| Port Scanning | Nmap | 1 |
| Web Discovery | EyeWitness, WhatWeb | 2 |
| Directory Fuzzing | Gobuster, ffuf | 2 |
| Vulnerability Scanning | Nikto, Nuclei | 2 |
| CMS Testing | WPScan | 1 |
| WAF Detection | wafw00f | 1 |
| SQL Injection | SQLMap | 1 |
| **Total** | | **13** |

---

## Installation Requirements

### Kali Linux (Recommended)
All tools come pre-installed on Kali Linux 2023.1+

### Debian/Ubuntu Installation
```bash
sudo apt update
sudo apt install -y amass subfinder sublist3r nmap eyewitness whatweb \
                    gobuster ffuf nikto nuclei wpscan wafw00f sqlmap
```

### Verify Installation
```bash
# Check tool versions
amass version
subfinder -version
nmap --version
gobuster version
nuclei -version
wpscan --version
sqlmap --version
```

---

## Configuration Files

### API Keys (Optional but Recommended)

**Amass**: `~/.config/amass/config.ini`
**Subfinder**: `~/.config/subfinder/provider-config.yaml`
**WPScan**: WPScan API token (register at https://wpscan.com)

### Rate Limiting
All tools in this suite are configured with conservative rate limits to avoid:
- Service disruption
- IP blocking
- Legal issues

---

## Safety Features

All tools in this automation suite are configured with:
- Rate limiting enabled
- Timeout controls
- Minimal risk/level settings (SQLMap)
- Passive modes where applicable
- Error handling
- Authorization checks

---

## Resources

### Official Documentation
- Kali Tools: https://www.kali.org/tools/
- OWASP Testing Guide: https://owasp.org/www-project-web-security-testing-guide/
- Bug Bounty Platforms: HackerOne, Bugcrowd, YesWeHack

### Learning Resources
- TryHackMe: https://tryhackme.com
- HackTheBox: https://www.hackthebox.com
- PentesterLab: https://pentesterlab.com

---

## Updates

Keep tools updated regularly:
```bash
sudo apt update && sudo apt upgrade -y
nuclei -update-templates
wpscan --update
```

---

**Last Updated**: November 2024
**Maintained by**: Kali Automation Suite Project
**License**: MIT (see LICENSE file)
