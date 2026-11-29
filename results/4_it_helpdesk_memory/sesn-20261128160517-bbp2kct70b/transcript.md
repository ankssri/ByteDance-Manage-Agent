# Helpdesk – Alex Tan


## 👤 User input

[Employee: Alex Tan <alex.tan@example.com>]

Hi, my VPN keeps dropping when I work from home on my MacBook Pro M3. I prefer short step-by-step answers.

- 🔧 **check_service_status** (custom tool (run by the app)): `{"service": "vpn"}`
- 🔧 **memory_tree** (tool): `{"path": "/memstore-20261128160507-xobs0xy6y6/"}`
  - ↳ {"path":"/memstore-20261128160507-xobs0xy6y6/","truncated":false}
  - 🛠️ app returned: `{"service": "vpn", "status": "degraded", "detail": "GlobalProtect gateway SG-2 has high latency since 08:40. Workaround: connect to gateway SG-1.", "checked_at": "2026-11-29T00:05"}`
- 🔧 **get_ticket_history** (custom tool (run by the app)): `{"employee_email": "alex.tan@example.com"}`
  - 🛠️ app returned: `{"employee_email": "alex.tan@example.com", "tickets": [{"id": "TCK-1001", "employee_email": "alex.tan@example.com", "title": "VPN drops every ~30 minutes", "category": "network", "priority": "medium", "status": "resolved", "created_at": "2026-11-12T23:22", "resolution": "Updated GlobalProtect to 6.2… *(+286 chars)*`

## 🤖 Agent

Hey Alex! Good to connect with you again — I see you had a similar VPN issue back in November that was resolved with a Gateway switch. Here's what's happening and what to do:

**1. Quick status check:** The SG-2 gateway is currently degraded (high latency since 08:40). That's likely the culprit.

**2. Try this first — switch gateway:**
   - Open GlobalProtect
   - Click the settings/menu icon (⚙)
   - Select **SG-1** from the gateway list
   - Reconnect

**3. If it still drops:**
   - Make sure you're on GlobalProtect version 6.2 or later (this fixed it for you last time — check via GlobalProtect → About)
   - Restart your Mac's Wi-Fi (turn off, wait 10s, turn back on)

Let me know how it goes after switching to SG-1, and I'll save a ticket if we need one.

— Ava

- 🔧 **memory_write** (tool): `{"path": "/memstore-20261128160507-xobs0xy6y6/profile.md", "mode": "create", "content": "# Alex Tan - Profile\n\n- Email: alex.tan@example.com\n- Preferences: short step-by-step answers\n- Work pattern: works from home\n"}`
- 🔧 **memory_write** (tool): `{"path": "/memstore-20261128160507-xobs0xy6y6/devices.md", "mode": "create", "content": "# Devices\n\n- **Laptop:** MacBook Pro M3\n- **Monitor:** Dell U2723QE (second monitor, delivered to home address, TCK-1002)\n"}`
- 🔧 **memory_write** (tool): `{"mode": "create", "content": "# VPN Issues\n\n- **TCK-1001 (2026-11-12):** VPN drops every ~30 minutes.\n  - Resolution: Updated GlobalProtect to 6.2 and switched to gateway SG-1.\n\n- **2026-11-28 report:** VPN keeps dropping when working from home on MacBook Pro M3.\n  - SG-2 gateway was degraded… *(+155 chars)*`
  - ↳ {"path":"/memstore-20261128160507-xobs0xy6y6/profile.md","memory_version_id":"memver-20261128160541-swyscgo68g","content_sha256":"14c993033a63e6e300b460437e6923acb81ebb315db789197702daeb67033082","content_size_bytes":126,"truncated":false}
  - ↳ {"path":"/memstore-20261128160507-xobs0xy6y6/issues/vpn.md","memory_version_id":"memver-20261128160542-hx48mzt52e","content_sha256":"cb4f56a00e8ec9c432f706d19c2b76fffbe1f3eae163c32c05e4ad7637992741","content_size_bytes":353,"truncated":false}
  - ↳ {"path":"/memstore-20261128160507-xobs0xy6y6/devices.md","memory_version_id":"memver-20261128160542-9pnco60z5b","content_sha256":"f23106d2d19af113c2af2b6dbe8f6f6add0e0835611d13984fb419bb97af5b93","content_size_bytes":122,"truncated":false}

## 🤖 Agent

Hey Alex! Good to connect with you again — I see you had a similar VPN issue back in November that was resolved with a gateway switch. Here's what's happening and what to do:

**1. Quick status check:** The SG-2 gateway is currently degraded (high latency since 08:40). That's likely the culprit.

**2. Try this first — switch gateway:**
   - Open GlobalProtect
   - Click the settings/menu icon (⚙)
   - Select **SG-1** from the gateway list
   - Reconnect

**3. If it still drops:**
   - Make sure you're on GlobalProtect version 6.2 or later (this fixed it for you last time — check via GlobalProtect → About)
   - Restart your Mac's Wi-Fi (turn off, wait 10s, turn back on)

Let me know how it goes after switching to SG-1, and I'll open a ticket if we need one.

— Ava

