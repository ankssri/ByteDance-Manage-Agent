# VPN Issues

- **TCK-1001 (2026-11-12):** VPN drops every ~30 minutes.
  - Resolution: Updated GlobalProtect to 6.2 and switched to gateway SG-1.

- **2026-11-28 report:** VPN keeps dropping when working from home on MacBook Pro M3.
  - SG-2 gateway was degraded (high latency) at time of report.
  - Suggested switching to SG-1 gateway as workaround.