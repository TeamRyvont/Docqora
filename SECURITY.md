# Security Policy

Docqora is published by Ryvont. We take security reports seriously and thank everyone who reports a problem responsibly.

## Supported Versions

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | No, please update first |

Fixes go into the next release. Every release is built by GitHub Actions from the source in this repository.

## Reporting A Vulnerability

Please report it privately. Do not open a public issue.

1. Open the **Security** tab of this repository.
2. Choose **Report a vulnerability**.
3. Say what is affected, how to reproduce it, and what an attacker could gain.

If you cannot use GitHub, email [info@ryvont.com](mailto:info@ryvont.com) with the subject "Security: Docqora".

We reply within seven days, keep you updated while we work on a fix, and credit you in the release notes unless you ask us not to.

## What Counts

- A crash, hang or runaway memory use when opening a document (`.docx`, `.doc`, `.odt`, `.rtf`, `.html`, `.md`, `.tex`).
- A document that runs code, reads files or reaches the network when it is opened.
- A way for `docqora-cli` to write outside the paths it was given.
- A problem in a release package or in the update and install scripts.
