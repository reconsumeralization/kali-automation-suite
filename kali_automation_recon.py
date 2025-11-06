#!/usr/bin/env python3
"""
Kali Tools Automation - Reconnaissance Workflow
Integrates: amass, subfinder, sublist3r, nmap, eyewitness, whatweb, nuclei
Author: Security Research Workspace
"""

import subprocess
import sys
import json
import re
from pathlib import Path
from datetime import datetime
import time

class ReconAutomation:
    """Automated reconnaissance using Kali tools"""

    def __init__(self, target_domain, output_dir):
        # SECURITY: Validate domain name to prevent command injection
        # Check original input (before stripping) to ensure no whitespace
        if target_domain != target_domain.strip():
            raise ValueError(f"Invalid domain name (contains leading/trailing whitespace): {repr(target_domain)}")

        if not self._is_valid_domain(target_domain):
            raise ValueError(f"Invalid domain name: {target_domain}")

        self.target = target_domain.strip()  # Use sanitized version
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results = {
            "target": target_domain,
            "timestamp": self.timestamp,
            "phases": {}
        }

    @staticmethod
    def _is_valid_domain(domain):
        """Validate domain name format to prevent injection attacks"""
        # Strip whitespace and check for empty string
        domain = domain.strip()
        if not domain:
            return False

        # Check for whitespace or control characters (includes newlines, tabs, etc)
        if any(c.isspace() or ord(c) < 32 for c in domain):
            return False

        # Allow valid domain names: letters, numbers, dots, hyphens
        # No spaces, semicolons, pipes, or other shell metacharacters
        domain_regex = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        return bool(re.match(domain_regex, domain)) and len(domain) <= 253

    def log(self, message, level="INFO"):
        """Logging with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def run_command(self, cmd_list, output_file=None, timeout=3600):
        """Execute command safely with error handling

        Args:
            cmd_list: Command as a list (e.g., ['amass', 'enum', '-d', domain])
            output_file: Optional file to save stdout
            timeout: Command timeout in seconds
        """
        if isinstance(cmd_list, str):
            raise ValueError("cmd_list must be a list, not a string (for security)")

        self.log(f"Executing: {' '.join(cmd_list)}")
        try:
            result = subprocess.run(
                cmd_list,
                shell=False,  # SECURITY: Never use shell=True with user input
                capture_output=True,
                text=True,
                timeout=timeout
            )

            if output_file:
                Path(output_file).write_text(result.stdout)
                self.log(f"Output saved to: {output_file}")

            if result.returncode != 0 and result.stderr:
                self.log(f"Warning: {result.stderr[:200]}", "WARN")

            return result.returncode == 0, result.stdout

        except subprocess.TimeoutExpired:
            self.log(f"Command timed out after {timeout}s", "ERROR")
            return False, ""
        except Exception as e:
            self.log(f"Error executing command: {e}", "ERROR")
            return False, ""

    def phase_1_subdomain_enum(self):
        """Phase 1: Subdomain enumeration using multiple tools"""
        self.log("=" * 60)
        self.log("PHASE 1: Subdomain Enumeration")
        self.log("=" * 60)

        phase_dir = self.output_dir / "01_subdomains"
        phase_dir.mkdir(exist_ok=True)

        subdomains = set()

        # Tool 1: Amass (passive only for stealth)
        self.log("Running Amass (passive mode)...")
        amass_out = phase_dir / "amass.txt"
        success, _ = self.run_command(
            ["amass", "enum", "-passive", "-d", self.target, "-o", str(amass_out)],
            timeout=600
        )
        if success and amass_out.exists():
            subdomains.update(amass_out.read_text().strip().split('\n'))
            self.log(f"Amass found {len(subdomains)} subdomains")

        # Tool 2: Subfinder
        self.log("Running Subfinder...")
        subfinder_out = phase_dir / "subfinder.txt"
        success, _ = self.run_command(
            ["subfinder", "-d", self.target, "-silent", "-o", str(subfinder_out)],
            timeout=300
        )
        if success and subfinder_out.exists():
            new_subs = set(subfinder_out.read_text().strip().split('\n'))
            subdomains.update(new_subs)
            self.log(f"Subfinder found {len(new_subs)} subdomains (total: {len(subdomains)})")

        # Tool 3: Sublist3r (optional, can be slow)
        # Uncomment if you want comprehensive enumeration
        # self.log("Running Sublist3r...")
        # sublist3r_out = phase_dir / "sublist3r.txt"
        # self.run_command(f"sublist3r -d {self.target} -o {sublist3r_out}", timeout=600)

        # Combine and deduplicate
        all_subs_file = phase_dir / "all_subdomains.txt"
        all_subs_file.write_text('\n'.join(sorted(subdomains)))

        self.results['phases']['subdomain_enum'] = {
            'total_subdomains': len(subdomains),
            'output_file': str(all_subs_file)
        }

        self.log(f"Phase 1 Complete: Found {len(subdomains)} unique subdomains")
        return all_subs_file

    def phase_2_port_scanning(self, targets_file):
        """Phase 2: Port scanning with nmap"""
        self.log("=" * 60)
        self.log("PHASE 2: Port Scanning")
        self.log("=" * 60)

        phase_dir = self.output_dir / "02_port_scan"
        phase_dir.mkdir(exist_ok=True)

        # Quick port scan for common web ports
        self.log("Running Nmap port scan (common web ports)...")
        nmap_base = phase_dir / f"nmap_{self.timestamp}"

        # Using -Pn to skip ping, -T4 for speed, common web ports
        cmd = [
            "nmap", "-Pn", "-T4",
            "-p", "80,443,8000,8080,8443,8888,3000,5000",
            "--open",
            "-iL", str(targets_file),
            "-oA", str(nmap_base)
        ]

        success, _ = self.run_command(cmd, timeout=1800)

        # Parse nmap XML for live hosts
        live_hosts = []
        xml_file = Path(f"{nmap_base}.xml")
        if xml_file.exists():
            # Simple parsing - extract hosts with open ports
            xml_content = xml_file.read_text()
            import re
            hosts = re.findall(r'<address addr="([^"]+)".*?addrtype="ipv4"', xml_content)
            live_hosts = list(set(hosts))

        live_hosts_file = phase_dir / "live_hosts.txt"
        live_hosts_file.write_text('\n'.join(live_hosts))

        self.results['phases']['port_scanning'] = {
            'live_hosts': len(live_hosts),
            'output_files': {
                'nmap_xml': str(xml_file),
                'live_hosts': str(live_hosts_file)
            }
        }

        self.log(f"Phase 2 Complete: Found {len(live_hosts)} live hosts")
        return live_hosts_file

    def phase_3_web_discovery(self, targets_file):
        """Phase 3: Web technology detection and screenshot"""
        self.log("=" * 60)
        self.log("PHASE 3: Web Discovery & Technology Detection")
        self.log("=" * 60)

        phase_dir = self.output_dir / "03_web_discovery"
        phase_dir.mkdir(exist_ok=True)

        # Read targets
        targets = targets_file.read_text().strip().split('\n')
        if not targets or targets == ['']:
            self.log("No targets for web discovery", "WARN")
            return

        # Technology detection with whatweb
        self.log("Running WhatWeb technology detection...")
        whatweb_out = phase_dir / "whatweb.json"

        # Build URL list
        urls = []
        for target in targets[:50]:  # Limit to first 50 for speed
            if target.strip():
                urls.append(f"http://{target.strip()}")
                urls.append(f"https://{target.strip()}")

        urls_file = phase_dir / "urls.txt"
        urls_file.write_text('\n'.join(urls))

        # WhatWeb scan
        self.run_command(
            ["whatweb", "-i", str(urls_file), f"--log-json={whatweb_out}", "-t", "10"],
            timeout=600
        )

        # EyeWitness screenshots (optional, can be slow)
        # Uncomment for screenshots
        # self.log("Taking screenshots with EyeWitness...")
        # eyewitness_dir = phase_dir / "eyewitness"
        # self.run_command(
        #     f"eyewitness -f {urls_file} --web -d {eyewitness_dir} --no-prompt",
        #     timeout=1800
        # )

        self.results['phases']['web_discovery'] = {
            'urls_analyzed': len(urls),
            'whatweb_output': str(whatweb_out)
        }

        self.log(f"Phase 3 Complete: Analyzed {len(urls)} URLs")

    def phase_4_vulnerability_scan(self, targets_file):
        """Phase 4: Basic vulnerability scanning"""
        self.log("=" * 60)
        self.log("PHASE 4: Vulnerability Scanning")
        self.log("=" * 60)

        phase_dir = self.output_dir / "04_vuln_scan"
        phase_dir.mkdir(exist_ok=True)

        # Read targets
        targets = targets_file.read_text().strip().split('\n')
        if not targets or targets == ['']:
            self.log("No targets for vulnerability scanning", "WARN")
            return

        # Nuclei scan with common templates
        self.log("Running Nuclei vulnerability scan...")
        nuclei_out = phase_dir / "nuclei_results.json"

        # Build URL list
        urls = []
        for target in targets[:20]:  # Limit for OpSec
            if target.strip():
                urls.append(f"https://{target.strip()}")

        urls_file = phase_dir / "urls_for_nuclei.txt"
        urls_file.write_text('\n'.join(urls))

        # Run Nuclei with low-severity templates only (for stealth)
        self.run_command(
            ["nuclei", "-l", str(urls_file), "-t", "cves/", "-severity", "low,medium", "-json", "-o", str(nuclei_out), "-rate-limit", "10"],
            timeout=1800
        )

        # Count findings
        findings_count = 0
        if nuclei_out.exists():
            findings_count = len(nuclei_out.read_text().strip().split('\n'))

        self.results['phases']['vulnerability_scan'] = {
            'targets_scanned': len(urls),
            'findings': findings_count,
            'output_file': str(nuclei_out)
        }

        self.log(f"Phase 4 Complete: {findings_count} potential findings")

    def generate_report(self):
        """Generate final report"""
        self.log("=" * 60)
        self.log("Generating Final Report")
        self.log("=" * 60)

        report_file = self.output_dir / f"recon_report_{self.timestamp}.json"
        report_file.write_text(json.dumps(self.results, indent=2))

        # Text summary
        summary_file = self.output_dir / f"summary_{self.timestamp}.txt"
        summary = f"""
Reconnaissance Report for {self.target}
{'=' * 60}
Timestamp: {self.timestamp}

RESULTS SUMMARY:
{'-' * 60}
"""
        for phase, data in self.results['phases'].items():
            summary += f"\n{phase.upper().replace('_', ' ')}:\n"
            for key, value in data.items():
                summary += f"  - {key}: {value}\n"

        summary += f"\n{'=' * 60}\n"
        summary += f"Full results available in: {self.output_dir}\n"
        summary += f"JSON report: {report_file}\n"

        summary_file.write_text(summary)

        print("\n" + summary)
        self.log(f"Report saved to: {report_file}")

    def run_full_workflow(self):
        """Execute complete reconnaissance workflow"""
        start_time = time.time()

        self.log(f"Starting reconnaissance for: {self.target}")
        self.log(f"Output directory: {self.output_dir}")

        try:
            # Phase 1: Subdomain enumeration
            subdomains_file = self.phase_1_subdomain_enum()

            # Phase 2: Port scanning
            if subdomains_file and subdomains_file.exists():
                live_hosts_file = self.phase_2_port_scanning(subdomains_file)

                # Phase 3: Web discovery
                if live_hosts_file and live_hosts_file.exists():
                    self.phase_3_web_discovery(live_hosts_file)

                    # Phase 4: Vulnerability scanning
                    self.phase_4_vulnerability_scan(live_hosts_file)

            # Generate report
            self.generate_report()

            elapsed = time.time() - start_time
            self.log(f"Reconnaissance complete in {elapsed:.2f} seconds")

        except KeyboardInterrupt:
            self.log("Workflow interrupted by user", "WARN")
            self.generate_report()
        except Exception as e:
            self.log(f"Workflow error: {e}", "ERROR")
            self.generate_report()

def main():
    """Main entry point"""
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <target_domain> <output_directory>")
        print(f"\nExample: {sys.argv[0]} example.com ~/recon_results/example")
        print(f"\nThis tool performs:")
        print(f"  1. Subdomain enumeration (amass, subfinder)")
        print(f"  2. Port scanning (nmap)")
        print(f"  3. Web technology detection (whatweb)")
        print(f"  4. Vulnerability scanning (nuclei)")
        print(f"\nNote: Only run against authorized targets!")
        sys.exit(1)

    target_domain = sys.argv[1]
    output_dir = sys.argv[2]

    # Confirm authorization
    print(f"\n{'=' * 60}")
    print(f"AUTHORIZATION CHECK")
    print(f"{'=' * 60}")
    print(f"Target: {target_domain}")
    print(f"Output: {output_dir}")
    print(f"\nThis tool will perform active reconnaissance!")
    print(f"Ensure you have proper authorization before proceeding.")

    response = input("\nDo you have authorization to test this target? (yes/no): ")
    if response.lower() != 'yes':
        print("Exiting. Authorization required.")
        sys.exit(0)

    # Run workflow
    recon = ReconAutomation(target_domain, output_dir)
    recon.run_full_workflow()

if __name__ == "__main__":
    main()
