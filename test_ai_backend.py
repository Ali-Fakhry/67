import argparse
import os
import sys
import time
from typing import Any, Dict, List, Optional

import httpx


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Test /health and /api/chat endpoints for Groq and Gemini providers."
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BACKEND_URL", "http://127.0.0.1:8000"),
        help="Base URL of the backend server (default: http://127.0.0.1:8000 or BACKEND_URL)",
    )
    parser.add_argument(
        "--message",
        default="Reply in one short sentence: what is a VLAN in computer networks?",
        help="Test prompt sent to /api/chat",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Request timeout in seconds (default: 30.0)",
    )
    parser.add_argument(
        "--providers",
        nargs="+",
        choices=["groq", "gemini"],
        default=["groq", "gemini"],
        help="Providers to test via /api/chat (default: groq gemini)",
    )
    return parser.parse_args()


def check_health(client: httpx.Client, base_url: str) -> Dict[str, Any]:
    url = f"{base_url}/health"
    t0 = time.perf_counter()
    resp = client.get(url)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if resp.status_code != 200:
        raise RuntimeError(f"/health returned HTTP {resp.status_code}: {resp.text}")

    data = resp.json()
    if not isinstance(data, dict):
        raise RuntimeError(f"/health returned non-JSON object: {data!r}")

    print(f"[PASS] GET /health ({elapsed_ms:.0f} ms) -> status={data.get('status')}, groq={data.get('groq_configured')}, gemini={data.get('gemini_configured')}")
    return data


def check_chat_provider(
    client: httpx.Client,
    base_url: str,
    provider: str,
    message: str,
) -> Dict[str, Any]:
    url = f"{base_url}/api/chat"
    payload = {
        "message": message,
        "provider": provider,
        "temperature": 0.3,
    }
    t0 = time.perf_counter()
    resp = client.post(url, json=payload)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if resp.status_code != 200:
        raise RuntimeError(f"/api/chat ({provider}) returned HTTP {resp.status_code}: {resp.text}")

    data = resp.json()
    if not isinstance(data, dict) or not str(data.get("reply", "")).strip():
        raise RuntimeError(f"/api/chat ({provider}) returned empty or invalid reply: {data!r}")

    preview = " ".join(str(data["reply"]).split())
    if len(preview) > 140:
        preview = preview[:137] + "..."

    print(
        f"[PASS] POST /api/chat provider={provider} model={data.get('model')} ({elapsed_ms:.0f} ms)"
    )
    print(f"       Reply: {preview}")
    return data


def main() -> int:
    args = parse_args()
    base_url = args.base_url.rstrip("/")
    failures: List[str] = []

    print(f"Testing backend at: {base_url}
")

    with httpx.Client(timeout=args.timeout) as client:
        try:
            health_data = check_health(client, base_url)
        except Exception as exc:
            msg = f"Health check failed: {exc}"
            print(f"[FAIL] {msg}")
            failures.append(msg)
            print("
Summary: 0 passed, 1 failed.")
            return 1

        for provider in args.providers:
            configured_key = f"{provider}_configured"
            if configured_key in health_data and health_data[configured_key] is False:
                print(
                    f"[SKIP] Provider '{provider}' is not configured on the server ({configured_key}=False)."
                )
                continue

            try:
                check_chat_provider(client, base_url, provider, args.message)
            except Exception as exc:
                err_msg = f"Provider '{provider}' failed: {exc}"
                print(f"[FAIL] {err_msg}")
                failures.append(err_msg)

    print("")
    if failures:
        print(f"Summary: {len(failures)} check(s) failed.")
        for item in failures:
            print(f"  - {item}")
        return 1

    print("Summary: All checks passed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
