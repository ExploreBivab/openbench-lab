# Contributing

## Report a problem
Open an issue with the toolkit version, Python version, operating system, a small anonymized/synthetic CSV, exact command, expected result, actual result, and independent reference calculation if possible.

## Submit improvements
1. Discuss changes affecting CSV formats, formulas, safety, or public interfaces in an issue.
2. Fork the repository and create a focused branch.
3. Add tests that fail before your fix and pass afterward.
4. Run `python -m unittest discover -s tests -v`.
5. Submit a pull request with the motivation, verification and any limitations.

Prefer standard-library implementations and preserve explicit units. Avoid inferring state of charge, safety or cell health from voltage alone. Do not fabricate results or use confidential datasets. Contributions are made under the project's MIT license; only contribute material you have permission to license.

## Review expectations
The maintainer should review calculations, runnable examples, errors, and security implications before merging. Keep issues and reproducible evidence visible. Be respectful and constructive; harassment or discriminatory behavior is not welcome.
