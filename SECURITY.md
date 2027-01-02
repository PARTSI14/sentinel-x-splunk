# Security policy

This repository is a personal cybersecurity portfolio or research/lab project. It is not a production security service. Use its examples only in systems and labs you are authorized to administer.

## Reporting a vulnerability

If GitHub's private vulnerability reporting is enabled, use the repository's **Security → Advisories → Report a vulnerability** option. Otherwise, contact the repository maintainer privately using a contact method they have made available. Please do not put credentials, personal information, real customer logs, exploit evidence, or sensitive configuration in public Issues, Pull Requests, or comments. Share a minimal reproducible description and affected version without sensitive data.

No response-time commitment or supported production release is implied. Reports are reviewed on a best-effort basis.

## Safe local use

- Use isolated labs, synthetic or appropriately authorized data, unique local credentials, and least privilege.
- Keep `.env`, private keys, tokens and sensitive exports outside version control. If a real secret was ever committed, revoke or rotate it; deleting the file alone is insufficient.
- Review dependency and image updates before use; public repository content has not been certified for production deployment.
