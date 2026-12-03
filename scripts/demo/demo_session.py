"""Sign in to the demo employee app once and keep the session cookie in a private file.

The reset script talks to the API with that cookie, so it never sees a password. Credentials are read
at runtime from ~/.ama-test-user-id (account) and ~/.ama-test-user (password) and are never printed.
The output file is written with mode 0600 and holds only the cookie header value.

Usage: python3 scripts/demo/demo_session.py [--base-url URL] [--out PATH]
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

DEFAULT_URL = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
DEFAULT_OUT = Path.home() / ".local/share/ama/demo-session.cookie"
PROVIDERS = ("https://login.microsoftonline.com", "https://login.microsoft.com")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_URL)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    from playwright.sync_api import sync_playwright

    account = (Path.home() / ".ama-test-user-id").read_text().strip()
    secret = (Path.home() / ".ama-test-user").read_text().strip()
    base = args.base_url.rstrip("/")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_context().new_page()
        page.goto(f"{base}/.auth/login/aad?post_login_redirect_uri=%2Fapp")
        sent = submitted = False
        deadline = time.monotonic() + 240
        while time.monotonic() < deadline:
            url = page.url
            if url.startswith(base) and submitted:
                break
            if url.startswith(PROVIDERS):
                email = page.locator("input[type=email]:visible")
                password = page.locator("input[name=passwd][type=password]:visible")
                if email.count() and not sent:
                    email.fill(account)
                    page.locator("input[type=submit]:visible").press("Enter", no_wait_after=True)
                    sent = True
                elif password.count() and sent and not submitted:
                    password.fill(secret)
                    page.locator("input[type=submit]:visible").press("Enter", no_wait_after=True)
                    submitted = True
                elif submitted:
                    no = page.get_by_role("button", name="No", exact=True)
                    if no.count() and no.is_visible():
                        no.press("Enter", no_wait_after=True)
            page.wait_for_timeout(1000)
        else:
            print("sign-in did not complete", file=sys.stderr)
            return 1
        host = base.split("//", 1)[1]
        cookies = [c for c in page.context.cookies() if host in c["domain"]]
        browser.close()
    header = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(header)
    print(f"session saved to {args.out} ({len(cookies)} cookies)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
