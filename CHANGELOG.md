# Changelog

## Unreleased
- Verified native MATLAB R2025b Update 7 benchmark: both synthetic traces passed at 1e-9 tolerance; documented execution logs.
- Document independent arithmetic benchmark and MATLAB reproduction script; add Excel report and subtle report attribution, LinkedIn header link. — browser audit hardening
- Correct unit suggestions for underscore-delimited headers and remapped columns.
- Add full-precision analyzed trace export, cumulative charge/SOC plots and captured analysis settings.
- Extend browser test coverage and CI.

## 0.3.0
- Configurable capacity screening (75% pass, 50% partial), distinctly labeled from remaining SOC.
- Browser and Python metrics and reports aligned; updated guide and examples.
- Browser source included with offline toolkit on main.

## 0.2.0
- Three-decimal voltage display and full-precision integration.
- Optional initial SOC and conditional estimated final SOC in reports and exports.
- Browser workflow, templates and reference guide.


## 0.1.0 — Initial release candidate
- Strict time/voltage/current CSV parser.
- Numerical capacity/energy integration with interpolated cutoff and duration limit.
- Optional reference capacity and threshold-based acceptance.
- Multi-file CLI reports, JSON, comparison CSV and shared-axis HTML comparison.
- Loopback-only dashboard with report export.
- Synthetic datasets, unit and integration tests, and CI configuration.
