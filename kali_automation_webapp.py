#!/usr/bin/env python3
"""
Kali Tools Automation - Web Application Testing Workflow
Integrates: gobuster, nikto, nuclei, sqlmap, wpscan, wafw00f
Author: Security Research Workspace

SECURITY: Fixed all command injection vulnerabilities by using shell=False
"""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
import time

class WebAppTesting:
    """Automated web application security testing"""

    def __init__(self, target_url, output_dir):
        # SECURITY: Validate URL format before processing
        self._validate_url(target_url)

        self.target = target_url
        self.parsed_url = urlparse(target_url)
        self.base_url = f"{self.parsed_url.scheme}://{self.parsed_url.netloc}"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results = {
            "target": target_url,
            "base_url": self.base_url,
            "timestamp": self.timestamp,
            "phases": {}
        }

    def _validate_url(self, url):
        """SECURITY: Validate URL to prevent injection attacks"""
        if not url.startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")

        # Block URLs with dangerous shell metacharacters
        dangerous_chars = [';', '|', '&', '$', '`', '\n', '\r', '\\']
        for char in dangerous_chars:
            if char in url:
                raise ValueError(f"URL contains dangerous character: {repr(char)}")

    def log(self, message, level="INFO"):
        """Logging with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def run_command(self, cmd, output_file=None, timeout=3600):
        """Execute command safely - SECURITY: uses shell=False to prevent injection"""
        # SECURITY: cmd must be a list, not a string
        if isinstance(cmd, str):
            raise ValueError("Command must be a list for security (shell=False)")

        self.log(f"Executing: {' '.join(cmd[:3])}...")
        try:
            result = subprocess.run(
                cmd,
                shell=False,  # SECURITY: Prevent command injection
                capture_output=True,
                text=True,
                timeout=timeout
            )

            if output_file:
                Path(output_file).write_text(result.stdout if result.stdout else result.stderr)
                self.log(f"Output saved to: {output_file}")

            if result.returncode != 0 and result.stderr:
                self.log(f"Warning: {result.stderr[:200]}", "WARN")

            return result.returncode == 0, result.stdout

        except subprocess.TimeoutExpired:
            self.log(f"Command timed out after {timeout}s", "ERROR")
            return False, ""
        except Exception as e:
            self.log(f"Error: {e}", "ERROR")
            return False, ""

    def phase_1_waf_detection(self):
        """Phase 1: WAF/Security detection"""
        self.log("=" * 60)
        self.log("PHASE 1: WAF & Security Detection")
        self.log("=" * 60)

        phase_dir = self.output_dir / "01_waf_detection"
        phase_dir.mkdir(exist_ok=True)

        # WAF detection with wafw00f
        self.log("Detecting WAF...")
        wafw00f_out = phase_dir / "wafw00f.txt"

        # SECURITY: Command as list
        success, output = self.run_command(
            ["wafw00f", self.target],
            output_file=wafw00f_out,
            timeout=120
        )

        waf_detected = "is behind" in output if output else False

        self.results['phases']['waf_detection'] = {
            'waf_detected': waf_detected,
            'output_file': str(wafw00f_out)
        }

        if waf_detected:
            self.log("WAF detected - proceed with caution!", "WARN")
        else:
            self.log("No WAF detected")

    def phase_2_directory_discovery(self):
        """Phase 2: Directory and file discovery"""
        self.log("=" * 60)
        self.log("PHASE 2: Directory Discovery")
        self.log("=" * 60)

        phase_dir = self.output_dir / "02_directory_discovery"
        phase_dir.mkdir(exist_ok=True)

        # Gobuster directory brute-forcing
        self.log("Running Gobuster directory scan...")
        gobuster_out = phase_dir / "gobuster.txt"

        # Using common wordlist
        wordlist = "/usr/share/wordlists/dirb/common.txt"

        # SECURITY: Command as list
        cmd = [
            "gobuster", "dir",
            "-u", self.base_url,
            "-w", wordlist,
            "-t", "20",  # 20 threads
            "--delay", "100ms",  # Rate limiting
            "-o", str(gobuster_out),
            "--no-error",
            "-q"
        ]

        success, output = self.run_command(cmd, timeout=600)

        # Count discovered paths
        paths_found = 0
        if gobuster_out.exists():
            paths_found = len([l for l in gobuster_out.read_text().split('\n') if l.strip()])

        # ffuf for additional fuzzing
        self.log("Running ffuf web fuzzer...")
        ffuf_out = phase_dir / "ffuf.json"

        # SECURITY: Command as list
        cmd = [
            "ffuf",
            "-u", f"{self.base_url}/FUZZ",
            "-w", wordlist,
            "-mc", "200,204,301,302,307,401,403",
            "-rate", "50",  # Rate limit
            "-o", str(ffuf_out),
            "-of", "json",
            "-s"  # Silent
        ]

        self.run_command(cmd, timeout=600)

        self.results['phases']['directory_discovery'] = {
            'paths_found': paths_found,
            'gobuster_output': str(gobuster_out),
            'ffuf_output': str(ffuf_out)
        }

        self.log(f"Phase 2 Complete: {paths_found} paths discovered")

    def phase_3_web_scanner(self):
        """Phase 3: Web vulnerability scanning"""
        self.log("=" * 60)
        self.log("PHASE 3: Web Vulnerability Scanning")
        self.log("=" * 60)

        phase_dir = self.output_dir / "03_web_scan"
        phase_dir.mkdir(exist_ok=True)

        # Nikto web scanner
        self.log("Running Nikto web server scanner...")
        nikto_out = phase_dir / "nikto.txt"

        # SECURITY: Command as list
        cmd = [
            "nikto",
            "-h", self.target,
            "-output", str(nikto_out),
            "-Format", "txt",
            "-Tuning", "123bde",  # Common tests
            "-maxtime", "300s"  # 5 minute limit
        ]

        self.run_command(cmd, timeout=400)

        # Count nikto findings
        nikto_findings = 0
        if nikto_out.exists():
            content = nikto_out.read_text()
            nikto_findings = content.count("+ ")

        # Nuclei template scan
        self.log("Running Nuclei vulnerability scan...")
        nuclei_out = phase_dir / "nuclei.json"

        # SECURITY: Command as list
        cmd = [
            "nuclei",
            "-u", self.target,
            "-t", "cves/,vulnerabilities/",
            "-severity", "low,medium,high,critical",
            "-json",
            "-o", str(nuclei_out),
            "-rate-limit", "10",
            "-bulk-size", "10"
        ]

        self.run_command(cmd, timeout=600)

        # Count nuclei findings
        nuclei_findings = 0
        if nuclei_out.exists():
            nuclei_findings = len(nuclei_out.read_text().strip().split('\n'))

        self.results['phases']['web_scan'] = {
            'nikto_findings': nikto_findings,
            'nuclei_findings': nuclei_findings,
            'nikto_output': str(nikto_out),
            'nuclei_output': str(nuclei_out)
        }

        self.log(f"Phase 3 Complete: Nikto={nikto_findings}, Nuclei={nuclei_findings} findings")

    def phase_4_cms_detection(self):
        """Phase 4: CMS-specific testing"""
        self.log("=" * 60)
        self.log("PHASE 4: CMS Detection & Testing")
        self.log("=" * 60)

        phase_dir = self.output_dir / "04_cms_detection"
        phase_dir.mkdir(exist_ok=True)

        # WordPress detection and scanning
        self.log("Checking for WordPress...")
        wpscan_out = phase_dir / "wpscan.txt"

        # Quick WordPress detection - SECURITY: Command as list
        cmd = [
            "wpscan",
            "--url", self.target,
            "--no-update",
            "--detection-mode", "passive",
            "-f", "cli-no-color"
        ]

        success, output = self.run_command(cmd, output_file=wpscan_out, timeout=300)

        is_wordpress = "WordPress" in output if output else False

        if is_wordpress:
            self.log("WordPress detected! Running full WPScan...")

            # Full WordPress scan - SECURITY: Command as list
            wpscan_full_out = phase_dir / "wpscan_full.json"
            cmd = [
                "wpscan",
                "--url", self.target,
                "--no-update",
                "--enumerate", "vp,vt,u",  # Vulnerable plugins, themes, users
                "--plugins-detection", "passive",
                "--format", "json",
                "-o", str(wpscan_full_out),
                "--random-user-agent",
                "--throttle", "500"  # Rate limiting
            ]

            self.run_command(cmd, timeout=600)

        self.results['phases']['cms_detection'] = {
            'is_wordpress': is_wordpress,
            'wpscan_output': str(wpscan_out) if is_wordpress else None
        }

        self.log(f"Phase 4 Complete: WordPress={'Yes' if is_wordpress else 'No'}")

    def phase_5_sql_injection_test(self):
        """Phase 5: SQL injection testing (passive/safe mode)"""
        self.log("=" * 60)
        self.log("PHASE 5: SQL Injection Testing (Safe Mode)")
        self.log("=" * 60)

        phase_dir = self.output_dir / "05_sql_injection"
        phase_dir.mkdir(exist_ok=True)

        # Check if URL has parameters
        if '?' not in self.target:
            self.log("No parameters in URL - skipping SQLMap", "WARN")
            self.results['phases']['sql_injection'] = {
                'tested': False,
                'reason': 'No parameters in URL'
            }
            return

        self.log("Running SQLMap (safe mode)...")
        sqlmap_out = phase_dir / "sqlmap.txt"

        # Very conservative SQLMap scan - SECURITY: Command as list
        cmd = [
            "sqlmap",
            "-u", self.target,
            "--batch",  # Non-interactive
            "--smart",  # Intelligent testing
            "--level=1",  # Minimal tests
            "--risk=1",  # Safe tests only
            "--technique=B",  # Boolean-based blind only
            "--threads=1",  # Single thread
            "--random-agent",
            "--delay=2",  # 2 second delay
            "--timeout=10",
            "--retries=1",
            f"--output-dir={phase_dir}"
        ]

        success, output = self.run_command(cmd, output_file=sqlmap_out, timeout=600)

        vulnerable = "Parameter: " in output if output else False

        self.results['phases']['sql_injection'] = {
            'tested': True,
            'vulnerable': vulnerable,
            'output_file': str(sqlmap_out)
        }

        if vulnerable:
            self.log("Potential SQL injection found!", "WARN")
        else:
            self.log("No SQL injection detected")

    def generate_report(self):
        """Generate comprehensive report"""
        self.log("=" * 60)
        self.log("Generating Report")
        self.log("=" * 60)

        # JSON report
        report_file = self.output_dir / f"webapp_report_{self.timestamp}.json"
        report_file.write_text(json.dumps(self.results, indent=2))

        # Text summary
        summary_file = self.output_dir / f"summary_{self.timestamp}.txt"
        summary = f"""
Web Application Security Test Report
{'=' * 60}
Target: {self.target}
Base URL: {self.base_url}
Timestamp: {self.timestamp}

RESULTS SUMMARY:
{'-' * 60}
"""

        for phase, data in self.results['phases'].items():
            summary += f"\n{phase.upper().replace('_', ' ')}:\n"
            for key, value in data.items():
                summary += f"  {key}: {value}\n"

        # Risk assessment
        summary += f"\n{'=' * 60}\n"
        summary += "RISK ASSESSMENT:\n"
        summary += f"{'-' * 60}\n"

        # Calculate risk score
        risk_factors = []

        if self.results['phases'].get('waf_detection', {}).get('waf_detected'):
            summary += "✓ WAF Detected (Lower attack surface)\n"
        else:
            summary += "✗ No WAF Detected\n"
            risk_factors.append("No WAF")

        web_scan = self.results['phases'].get('web_scan', {})
        if web_scan.get('nikto_findings', 0) > 10:
            summary += f"⚠ High number of Nikto findings ({web_scan['nikto_findings']})\n"
            risk_factors.append("High Nikto findings")

        if web_scan.get('nuclei_findings', 0) > 0:
            summary += f"⚠ Nuclei vulnerabilities found ({web_scan['nuclei_findings']})\n"
            risk_factors.append("Nuclei vulnerabilities")

        sql_test = self.results['phases'].get('sql_injection', {})
        if sql_test.get('vulnerable'):
            summary += "⚠⚠⚠ CRITICAL: SQL Injection vulnerability detected!\n"
            risk_factors.append("SQL Injection")

        if self.results['phases'].get('cms_detection', {}).get('is_wordpress'):
            summary += "ℹ WordPress detected - check WPScan results\n"

        summary += f"\n{'=' * 60}\n"
        summary += f"Full results: {self.output_dir}\n"
        summary += f"JSON report: {report_file}\n"

        summary_file.write_text(summary)

        print("\n" + summary)
        self.log(f"Report saved to: {report_file}")

    def run_full_workflow(self):
        """Execute complete web app testing workflow"""
        start_time = time.time()

        self.log(f"Starting web app testing for: {self.target}")
        self.log(f"Output directory: {self.output_dir}")

        try:
            # Phase 1: WAF detection
            self.phase_1_waf_detection()

            # Phase 2: Directory discovery
            self.phase_2_directory_discovery()

            # Phase 3: Web vulnerability scanning
            self.phase_3_web_scanner()

            # Phase 4: CMS detection
            self.phase_4_cms_detection()

            # Phase 5: SQL injection testing (safe mode)
            self.phase_5_sql_injection_test()

            # Generate report
            self.generate_report()

            elapsed = time.time() - start_time
            self.log(f"Testing complete in {elapsed:.2f} seconds")

        except KeyboardInterrupt:
            self.log("Workflow interrupted by user", "WARN")
            self.generate_report()
        except Exception as e:
            self.log(f"Workflow error: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            self.generate_report()

def main():
    """Main entry point"""
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <target_url> <output_directory>")
        print(f"\nExample: {sys.argv[0]} https://example.com ~/webapp_test_results/example")
        print(f"\nThis tool performs:")
        print(f"  1. WAF detection (wafw00f)")
        print(f"  2. Directory discovery (gobuster, ffuf)")
        print(f"  3. Web vulnerability scanning (nikto, nuclei)")
        print(f"  4. CMS detection and testing (wpscan)")
        print(f"  5. SQL injection testing - SAFE MODE ONLY (sqlmap)")
        print(f"\nNote: Only run against authorized targets!")
        print(f"      SQL testing uses minimal risk settings")
        sys.exit(1)

    target_url = sys.argv[1]
    output_dir = sys.argv[2]

    # Validate URL
    if not target_url.startswith(('http://', 'https://')):
        print("Error: URL must start with http:// or https://")
        sys.exit(1)

    # Confirm authorization
    print(f"\n{'=' * 60}")
    print(f"AUTHORIZATION CHECK")
    print(f"{'=' * 60}")
    print(f"Target: {target_url}")
    print(f"Output: {output_dir}")
    print(f"\nThis tool will perform active web application testing!")
    print(f"Ensure you have proper authorization before proceeding.")

    response = input("\nDo you have authorization to test this target? (yes/no): ")
    if response.lower() != 'yes':
        print("Exiting. Authorization required.")
        sys.exit(0)

    # Run workflow
    try:
        webapp_test = WebAppTesting(target_url, output_dir)
        webapp_test.run_full_workflow()
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
