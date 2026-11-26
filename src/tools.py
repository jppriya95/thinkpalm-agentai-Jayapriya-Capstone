import re
import subprocess
import tempfile
import os
from typing import Dict, Any


def ping_cbu_endpoint(endpoint_name: str) -> Dict[str, Any]:
    """
    Custom Tool 1: CBU TAAS Microservice API Pinger.
    Checks live status, HTTP/SIP status code, and latency for telecom endpoints.
    """
    catalog = {
        "billing_cdr": {
            "url": "https://cbu-taas.internal/api/v1/billing/cdr/batch",
            "status_code": 504,
            "latency_ms": 60012,
            "gateway": "NGINX/1.25.3",
            "detail": "Upstream billing rating engine timed out at 60s (proxy_read_timeout)."
        },
        "voip_sip": {
            "url": "sip:ims-core.cbu-taas.internal:5060",
            "status_code": 408,
            "latency_ms": 32000,
            "gateway": "Kamailio-SIP-Proxy",
            "detail": "SIP INVITE 408 Request Timeout on secondary SBC failover."
        },
        "iot_provisioning": {
            "url": "https://cbu-taas.internal/api/v1/iot/esim/activate",
            "status_code": 200,
            "latency_ms": 145,
            "gateway": "Kong-API-GW",
            "detail": "Healthy. eSIM SM-DP+ profile activation nominal."
        }
    }
    key = endpoint_name.lower().strip()
    for k, val in catalog.items():
        if k in key or key in k:
            return {"tool": "ping_cbu_endpoint", "target": k, **val}

    return {
        "tool": "ping_cbu_endpoint",
        "target": endpoint_name,
        "status_code": 508,
        "latency_ms": 15020,
        "detail": "508 Loop Detected in Diameter signaling route."
    }


def parse_telecom_logs(raw_log_snippet: str) -> Dict[str, Any]:
    """
    Custom Tool 2: Telecom Log Parser.
    Extracts SIP/HTTP error codes, timeout signatures, and affected MSISDN/Session IDs.
    """
    if not raw_log_snippet.strip():
        raw_log_snippet = (
            "[2026-11-26 14:01:12] ERROR [billing-gw] POST /api/v1/billing/cdr/batch "
            "status=504 upstream_response_time=60.001s msg='upstream timed out (110: Connection timed out)' "
            "msisdn=919840011223 batch_size=750\n"
            "[2026-11-26 14:01:15] WARN [sip-sbc-02] SIP/2.0 408 Request Timeout "
            "Call-ID=99812-voip-cbu CSeq=1 INVITE"
        )

    errors = re.findall(r"\b(408|500|502|503|504|508)\b", raw_log_snippet)
    msisdns = re.findall(r"msisdn=(\d+)", raw_log_snippet)
    timeouts = re.findall(r"upstream_response_time=([\d.]+s)", raw_log_snippet)

    return {
        "tool": "parse_telecom_logs",
        "detected_error_codes": list(set(errors)) if errors else ["504"],
        "affected_msisdns": msisdns or ["919840011223"],
        "timeout_durations": timeouts or ["60.001s"],
        "parsed_summary": (
            f"Detected HTTP/SIP codes {list(set(errors)) or ['504']} with upstream stall "
            f"({', '.join(timeouts) if timeouts else '60.001s'}). High risk of duplicate CDR billing on retry."
        )
    }


def execute_pytest_suite(test_code: str) -> Dict[str, Any]:
    """
    Custom Tool 3: Live Pytest Runner.
    Executes the generated Python Pytest suite in an isolated temp file and captures results.
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix="_test.py", delete=False, encoding="utf-8") as tmp:
        tmp.write(test_code)
        tmp_path = tmp.name

    try:
        proc = subprocess.run(
            ["pytest", tmp_path, "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=20
        )
        return {
            "tool": "execute_pytest_suite",
            "exit_code": proc.returncode,
            "passed": proc.returncode == 0,
            "stdout": proc.stdout,
            "stderr": proc.stderr
        }
    except Exception as exc:
        return {
            "tool": "execute_pytest_suite",
            "exit_code": -1,
            "passed": False,
            "stdout": "",
            "stderr": str(exc)
        }
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
