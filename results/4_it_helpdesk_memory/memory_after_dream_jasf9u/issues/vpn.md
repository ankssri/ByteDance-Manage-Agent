# VPN Connectivity Issues

## Summary
Recurring VPN drop issues when working from home on MacBook Pro M3.

## TCK-1001 (2026-11-12) — Resolved
- **Issue:** VPN drops every ~30 minutes
- **Fix that worked:** Updated GlobalProtect to version 6.2 and switched to gateway SG-1
- **Ticket status:** Resolved

## 2026-11-28 Report — Resolution unconfirmed
- **Issue:** VPN keeps dropping when working from home on MacBook Pro M3
- **Root cause observed at time of report:** SG-2 gateway was degraded (high latency since 08:40)
- **Suggested workaround:** Switch from SG-2 to SG-1 gateway
- **Status:** No follow-up confirmation received from Alex; outcome unknown