"""
A tiny fake IT ticketing system that lives in *your* app.

The agent cannot reach it directly. It calls these functions through **custom tools**: the
session pauses with `agent.custom_tool_use`, this app runs the function, and sends the result
back as `user.custom_tool_result`. That is how a Managed Agent plugs into private company systems.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta
from pathlib import Path

DB = Path(__file__).resolve().parent / "data" / "tickets.json"
_lock = threading.Lock()

SERVICE_STATUS = {
    "vpn": ("degraded", "GlobalProtect gateway SG-2 has high latency since 08:40. Workaround: connect to gateway SG-1."),
    "email": ("operational", "Exchange Online healthy."),
    "wifi": ("operational", "Office Wi-Fi (Corp-5G) healthy on all floors."),
    "sso": ("operational", "Okta SSO healthy."),
    "erp": ("maintenance", "SAP ERP planned maintenance 22:00–23:30 SGT tonight."),
    "printer": ("outage", "Level 3 printer PRN-L3-01 is offline; technician dispatched."),
    "laptop_provisioning": ("operational", "Laptop requests fulfilled within 3 business days."),
}

CUSTOM_TOOLS = [
    {
        "type": "custom", "name": "create_ticket",
        "description": "Create an IT support ticket in the company ticketing system. Use it when an issue needs follow-up "
                       "by IT staff (hardware faults, access requests, unresolved problems) or when the user asks for one. "
                       "Returns the ticket id.",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_email": {"type": "string", "description": "Email of the employee the ticket is for"},
                "title": {"type": "string", "description": "Short summary, max 80 chars"},
                "description": {"type": "string", "description": "Symptoms, steps already tried, device details"},
                "category": {"type": "string", "enum": ["hardware", "software", "network", "access", "other"]},
                "priority": {"type": "string", "enum": ["low", "medium", "high", "urgent"]},
            },
            "required": ["employee_email", "title", "description", "category", "priority"],
        },
    },
    {
        "type": "custom", "name": "get_ticket_history",
        "description": "List an employee's previous IT tickets (open and closed) with status and resolution notes.",
        "input_schema": {"type": "object", "properties": {"employee_email": {"type": "string"}},
                         "required": ["employee_email"]},
    },
    {
        "type": "custom", "name": "check_service_status",
        "description": "Check the live status of an internal IT service. Known services: " + ", ".join(SERVICE_STATUS),
        "input_schema": {"type": "object", "properties": {"service": {"type": "string"}}, "required": ["service"]},
    },
]


def _seed() -> list[dict]:
    now = datetime.now()
    return [
        {"id": "TCK-1001", "employee_email": "alex.tan@example.com", "title": "VPN drops every ~30 minutes",
         "category": "network", "priority": "medium", "status": "resolved",
         "created_at": (now - timedelta(days=16)).isoformat(timespec="minutes"),
         "resolution": "Updated GlobalProtect to 6.2 and switched to gateway SG-1."},
        {"id": "TCK-1002", "employee_email": "alex.tan@example.com", "title": "Request: second monitor",
         "category": "hardware", "priority": "low", "status": "closed",
         "created_at": (now - timedelta(days=40)).isoformat(timespec="minutes"),
         "resolution": "Dell U2723QE delivered to home address."},
        {"id": "TCK-1003", "employee_email": "priya.k@example.com", "title": "Cannot access ERP finance module",
         "category": "access", "priority": "high", "status": "open",
         "created_at": (now - timedelta(days=1)).isoformat(timespec="minutes"), "resolution": ""},
    ]


def load_tickets() -> list[dict]:
    with _lock:
        if not DB.exists():
            DB.parent.mkdir(parents=True, exist_ok=True)
            DB.write_text(json.dumps(_seed(), indent=2))
        return json.loads(DB.read_text())


def _save(tickets: list[dict]) -> None:
    with _lock:
        DB.write_text(json.dumps(tickets, indent=2))


def reset_tickets() -> None:
    _save(_seed())


def handle_tool(name: str, args: dict) -> tuple[dict, bool]:
    """Execute a custom tool. Returns (result, is_error). Validates input because the
    platform only checks that the model's arguments are valid JSON."""
    if name == "create_ticket":
        missing = [k for k in ("employee_email", "title", "description", "category", "priority") if not args.get(k)]
        if missing:
            return {"error": f"missing fields: {missing}"}, True
        tickets = load_tickets()
        tid = f"TCK-{1001 + len(tickets)}"
        t = {"id": tid, **{k: str(args[k]) for k in ("employee_email", "title", "description", "category", "priority")},
             "status": "open", "created_at": datetime.now().isoformat(timespec="minutes"), "resolution": "",
             "created_by": "helpdesk-agent"}
        tickets.append(t)
        _save(tickets)
        return {"ticket_id": tid, "status": "open", "sla": {"urgent": "2h", "high": "8h"}.get(t["priority"], "3 business days")}, False
    if name == "get_ticket_history":
        email = str(args.get("employee_email", "")).lower()
        rows = [t for t in load_tickets() if t.get("employee_email", "").lower() == email]
        return {"employee_email": email, "tickets": rows}, False
    if name == "check_service_status":
        svc = str(args.get("service", "")).lower().strip().replace(" ", "_")
        for key, (status, detail) in SERVICE_STATUS.items():
            if key in svc or svc in key:
                return {"service": key, "status": status, "detail": detail,
                        "checked_at": datetime.now().isoformat(timespec="minutes")}, False
        return {"service": svc, "status": "unknown", "known_services": list(SERVICE_STATUS)}, False
    return {"error": f"unknown tool {name}"}, True
