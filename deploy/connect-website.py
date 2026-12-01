"""Connect (or re-key) the ERP to a website environment in one step.

Makes a new random ERP_PULL_TOKEN, saves it as the website's Worker secret with wrangler, saves the
same value in the ERP's ITS Website Connection, enables it and runs one pull. The token is never
printed. Run it on a machine that has both `npx wrangler` (logged in) and `docker` access to the ERP,
for example the test PC; on a split setup follow docs/08-website-integration.md §4 by hand.

    python deploy/connect-website.py --web-dir ../ITSystems-Website/apps/web --env staging \
        --url https://itsystems-web-staging.itsystems-site.workers.dev
"""

import argparse
import secrets
import shutil
import subprocess
import sys

ERP_CODE = """
import sys, frappe
url, site = sys.argv[1], sys.argv[2]
token = sys.stdin.read()
frappe.init(site=site, sites_path=".")
frappe.connect()
try:
    frappe.set_user("Administrator")
    doc = frappe.get_single("ITS Website Connection")
    doc.base_url = url
    doc.api_token = token
    doc.page_size = doc.page_size or 50
    doc.enabled = 1
    doc.save()
    frappe.db.commit()
    print("ERP: connection saved and enabled")
    from its_erp.its_service_delivery.services.web_intake import pull_now
    result = pull_now()
    frappe.db.commit()
    print("ERP: pull result", result)
    if result["status"] == "Failed":
        print("ERP: the first pull failed; the scheduler retries every minute with backoff.")
finally:
    frappe.destroy()
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--web-dir",
        required=True,
        help="ITSystems-Website/apps/web (holds wrangler.jsonc)",
    )
    parser.add_argument(
        "--env",
        required=True,
        choices=["staging", "production"],
        help="wrangler environment",
    )
    parser.add_argument("--url", required=True, help="the website's public URL")
    parser.add_argument(
        "--container", default="its-erp-backend-1", help="ERP backend container"
    )
    parser.add_argument("--site", default="erp.localhost", help="Frappe site name")
    args = parser.parse_args()

    token = secrets.token_hex(32)  # 64 characters; the website requires at least 32

    npx = shutil.which("npx.cmd") or shutil.which("npx")
    if not npx:
        print("npx not found: install Node.js, or follow docs/08 §4 by hand.")
        return 1
    print(f"Website: saving ERP_PULL_TOKEN on {args.env}...")
    web = subprocess.run(
        [npx, "wrangler", "secret", "put", "ERP_PULL_TOKEN", "--env", args.env],
        input=token,
        check=False,
        text=True,
        cwd=args.web_dir,
    )
    if web.returncode != 0:
        print("Website: wrangler failed; nothing was changed in the ERP.")
        return 1

    print("ERP: saving the connection...")
    erp = subprocess.run(
        [
            "docker",
            "exec",
            "-i",
            "-w",
            "/home/frappe/frappe-bench/sites",
            args.container,
            "/home/frappe/frappe-bench/env/bin/python",
            "-c",
            ERP_CODE,
            args.url,
            args.site,
        ],
        input=token,
        check=False,
        text=True,
    )
    if erp.returncode != 0:
        print("ERP: saving failed. Run again; it makes a fresh token for both sides.")
        return 1
    print("Done. The connection is saved; website requests are pulled every minute.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
