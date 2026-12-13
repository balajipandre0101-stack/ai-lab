"""Create 20 sample IT support policy documents for Day 12."""

from pathlib import Path

POLICY_DIR = Path("data/day12/policies")

POLICIES = [
    (
        "password_policy",
        "Password Policy",
        "Passwords must contain at least 12 characters. Users should never share passwords. Passwords must be changed immediately if compromise is suspected.",  # noqa: E501
    ),
    (
        "account_lockout",
        "Account Lockout",
        "An account is temporarily locked after five consecutive failed login attempts. Users should contact the IT service desk to request account recovery.",  # noqa: E501
    ),
    (
        "access_request",
        "Access Requests",
        "Employees must submit an access request through the IT service portal. The employee's manager must approve access before it is granted.",  # noqa: E501
    ),
    (
        "email_security",
        "Email Security",
        "Employees must not open suspicious email attachments or click unknown links. Suspected phishing emails must be reported to the security team.",  # noqa: E501
    ),
    (
        "vpn_access",
        "VPN Access",
        "Remote employees must use the approved company VPN to access internal systems. Multi-factor authentication is required for VPN connections.",  # noqa: E501
    ),
    (
        "laptop_usage",
        "Laptop Usage",
        "Company laptops are intended primarily for business activities. Employees must lock their screens when leaving their workstations.",  # noqa: E501
    ),
    (
        "software_installation",
        "Software Installation",
        "Employees must request approval before installing software on company devices. Only approved and licensed software may be installed.",  # noqa: E501
    ),
    (
        "data_backup",
        "Data Backup",
        "Important business files must be stored in approved company storage locations. Users should not rely only on local laptop storage.",  # noqa: E501
    ),
    (
        "incident_reporting",
        "Incident Reporting",
        "Employees must report suspected security incidents to the IT service desk immediately. Reports should include the affected system and a description of the issue.",  # noqa: E501
    ),
    (
        "device_loss",
        "Lost Device Policy",
        "A lost or stolen company device must be reported immediately to the IT security team so that access can be restricted.",  # noqa: E501
    ),
    (
        "remote_work",
        "Remote Work Policy",
        "Employees working remotely must use secure networks and follow company security requirements. Public Wi-Fi should not be used for sensitive business activities.",  # noqa: E501
    ),
    (
        "printer_support",
        "Printer Support",
        "Printer issues should be reported through the IT service portal. Users should include the printer location and a description of the error.",  # noqa: E501
    ),
    (
        "network_support",
        "Network Support",
        "Network connectivity issues should be reported with the affected device, location, and error details. Users should check basic cable and Wi-Fi connections first.",  # noqa: E501
    ),
    (
        "software_support",
        "Software Support",
        "Software errors should be reported with the application name, error message, and steps to reproduce the problem.",  # noqa: E501
    ),
    (
        "hardware_repair",
        "Hardware Repair",
        "Employees must raise a service ticket for hardware failures. Devices should not be opened or repaired by unauthorized personnel.",  # noqa: E501
    ),
    (
        "employee_onboarding",
        "Employee Onboarding",
        "New employees must receive approved system accounts and access based on their job responsibilities. Managers are responsible for confirming required access.",  # noqa: E501
    ),
    (
        "employee_offboarding",
        "Employee Offboarding",
        "When an employee leaves the company, their system access must be revoked according to the approved offboarding process.",  # noqa: E501
    ),
    (
        "data_classification",
        "Data Classification",
        "Company information must be handled according to its classification. Confidential information must only be shared with authorized recipients.",  # noqa: E501
    ),
    (
        "meeting_security",
        "Meeting Security",
        "Employees should use approved meeting platforms for business discussions. Meeting links must not be shared with unauthorized participants.",  # noqa: E501
    ),
    (
        "service_desk",
        "IT Service Desk",
        "Employees should raise IT support requests through the service portal. Each request should include a clear description, impact, and relevant supporting information.",  # noqa: E501
    ),
]


def main() -> None:
    """Generate the Markdown policy files."""
    POLICY_DIR.mkdir(parents=True, exist_ok=True)

    for index, (filename, title, content) in enumerate(POLICIES, start=1):
        markdown = (
            f"# {title}\n\n"
            f"## Policy Details\n\n"
            f"{content}\n\n"
            f"## Document Information\n\n"
            f"- Policy ID: POL-{index:03d}\n"
            f"- Section: {title}\n"
        )
        (POLICY_DIR / f"{filename}.md").write_text(
            markdown,
            encoding="utf-8",
        )

    print("Total Markdown documents created:", len(POLICIES))
    print("Output directory:", POLICY_DIR)


if __name__ == "__main__":
    main()
