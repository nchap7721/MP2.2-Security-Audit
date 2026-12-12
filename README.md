# CS456 - MP2.2 Security Audit

## Project Overview

This project is a security assessment of the Secure Task Manager
application created by the team Me, Myself, and I.

This audit was to verify the application's stated
security requirements and investigate potential security weaknesses.

## Target Repository

https://github.com/TitantetharCSU/MP2.1-SecureByDesign

## Files

- audit_requirements.py - Security requirement verification tests.
- audit_breakers.py - Architecture breaker investigations.

## Setup Instructions

1. Clone the target repository.
2. Follow the setup instructions in the target repository's README.
3. Download both Python audit files from this repository.
4. Place both files in the same directory as app.py.
5. Run the following commands using the Python virtual environment.

### Requirement Verification

```powershell
.\.venv\Scripts\python.exe -m unittest -v audit_requirements
```

### Architecture Breaker Tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v audit_breakers
```

Both testing files use temporary databases and do not require
modifications to the original application.

## Requirement Verification Results

| Requirement | Result |
|---|---|
| SR-04: Session validation | Pass |
| SR-06: Session invalidation | Pass |
| SR-07: Resource ownership | Pass |
| SR-08: Administrator access control | Pass |

All five independent requirement tests passed.

## Architecture Breaker Findings

- AB-01: No login rate limiting was observed.
- AB-02: The Secure cookie flag was disabled by default.
- AB-03: The session remained active after 500 simulated minutes.

All three investigations were completed successfully.

## Recommendations

- Implement login rate limiting.
- Enforce HTTPS and Secure cookies in production.
- Implement an absolute session timeout.

## Testing Environment

- Windows
- Python
- Flask
- SQLite
- unittest

All testing was performed locally for educational purposes.
