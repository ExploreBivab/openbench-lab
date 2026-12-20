# Security

OpenBench Lab is intended to run locally, not as a network-facing server. Do not expose the server to the internet or add public port forwarding. The server binds only to IPv4 loopback, checks Host and Origin and limits HTTP request size. It does not authenticate local clients, provide multi-user isolation, or constitute a formally audited security boundary.

Use the repository's private vulnerability reporting if enabled; otherwise contact the maintainer without publicly posting exploit details or secrets. Include the version, affected components, impact and a minimal reproduction.

Treat CSV files from unknown sources with caution. The comparison exporter escapes spreadsheet formula-like dataset names. No macros, external scripts or network assets are included in reports.
