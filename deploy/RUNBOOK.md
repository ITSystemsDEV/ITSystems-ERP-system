# ERP server runbook (office LAN)

For the IT administrator who installs and runs the ERP server. Design: `docs/00-technical-plan.md` §4, ADR-006.

## 1. Prepare the server (once)

1. Machine: 4 cores, 16 GB RAM, 2 × 512 GB SSD (RAID 1), UPS, wired gigabit.
2. Install **Ubuntu Server 24.04 LTS**, with OpenSSH, and turn on automatic security updates:
   ```bash
   sudo apt update && sudo apt -y full-upgrade
   sudo apt -y install unattended-upgrades restic git
   sudo dpkg-reconfigure -plow unattended-upgrades
   ```
3. Give it a **static LAN IP** (or a DHCP reservation) and add a DNS entry on the office router: `erp.itsystems.lan → <server IP>`.
4. Install Docker Engine and the Compose plugin (official instructions: docs.docker.com/engine/install/ubuntu), then `sudo usermod -aG docker <admin user>`.
5. Firewall:
   ```bash
   sudo ufw default deny incoming
   sudo ufw allow from <admin PC IP> to any port 22 proto tcp
   sudo ufw allow from <office subnet, e.g. 192.168.1.0/24> to any port 443 proto tcp
   sudo ufw allow from <office subnet> to any port 80 proto tcp   # redirects to 443
   sudo ufw enable
   ```
   On the router: **no port forwarding** to this server.
6. SSH: key login only (`PasswordAuthentication no` in `/etc/ssh/sshd_config`).

## 2. Install the ERP (once)

```bash
sudo mkdir -p /opt/its-erp && sudo chown "$USER" /opt/its-erp
git clone https://github.com/ITSystemsDEV/ITSystems-ERP-system.git /opt/its-erp
cd /opt/its-erp
bash deploy/build-image.sh                 # 15–30 minutes the first time
cp deploy/env.example deploy/.env && chmod 600 deploy/.env
nano deploy/.env                           # set ERP_IMAGE_TAG, passwords (openssl rand -base64 32)
cd deploy
docker compose up -d
docker compose --profile setup run --rm create-site
docker compose ps                          # all services "running"; configurator "exited (0)"
```

Open `https://erp.itsystems.lan`, sign in as Administrator, change the password, enable two-factor (System Settings), then run the setup wizard (company IT Systems Egypt, currency EGP, time zone Africa/Cairo).

## 3. Trust the internal certificate (each company device, once)

```bash
docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt ./its-erp-root.crt
```

- Windows: double-click the file → Install certificate → Local machine → "Trusted Root Certification Authorities" (or push it by group policy).
- macOS: Keychain Access → System → import → "Always trust".
- Android / iOS: install it as a CA certificate from Settings.

## 4. Connect the website

1. Generate a token: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.
2. Website (from the `ITSystems-Website` repo): `pnpm --filter @itsystems/web exec wrangler secret put ERP_PULL_TOKEN --env production` and paste the token.
3. ERP Desk → **ITS Website Connection**: Website URL, API token, Enabled → Save → **Pull now**.
4. Send a test request on the website; an Issue appears within a minute.

Details and rotation: `docs/08-website-integration.md`.

## 5. Backups

```bash
sudo mkdir -p /srv/backups/its-erp        # ideally a NAS mount
sudo crontab -e
# 0 1 * * *  /opt/its-erp/deploy/backup.sh >> /var/log/its-erp-backup.log 2>&1
```

Monthly: `sudo bash /opt/its-erp/deploy/restore-test.sh` and note the result in §9.

## 6. Update to a new version

```bash
cd /opt/its-erp && git pull
bash deploy/build-image.sh                 # prints the new tag
sudo /opt/its-erp/deploy/backup.sh         # backup before every upgrade
sed -i "s/^ERP_IMAGE_TAG=.*/ERP_IMAGE_TAG=<new tag>/" deploy/.env
cd deploy && docker compose up -d --renew-anon-volumes && docker compose --profile setup run --rm migrate
```

`--renew-anon-volumes` matters: each Frappe container keeps `sites/assets` in an anonymous volume, and a plain `up -d` carries the old one over, so new CSS and JavaScript bundles from the image would not be served. Renewing it copies the new image's assets; no data lives there.

**Restarting one service:** after `docker compose restart backend` (or `websocket`), also restart `frontend`. Its nginx looks up the backend's address once at start, so it returns 502 Bad Gateway until it is restarted.

**Rollback:** set `ERP_IMAGE_TAG` back to the previous tag, `docker compose up -d --renew-anon-volumes`; if the migration changed data, restore the pre-upgrade backup (§8).

## 7. Everyday checks

| Check | Command / place |
| --- | --- |
| Services up | `docker compose ps` |
| Logs | `docker compose logs -f backend scheduler queue-long` |
| Scheduler on | `docker compose exec backend bench --site all doctor` |
| Website intake | Desk → ITS Website Connection (Status) and ITS Web Intake Log |
| Disk | `df -h /var/lib/docker /srv/backups` (alert above 80 %) |

**Known problems**

| Symptom | Cause | Fix |
| --- | --- | --- |
| 502 Bad Gateway after restarting `backend` | nginx in `frontend` kept the old backend address | `docker compose restart frontend` |
| "Last attempt" on ITS Website Connection stops moving; scheduled jobs stall | The host clock jumped forward, so `Scheduled Job Type.last_execution` is in the future | Fix the clock (NTP), then set those `last_execution` values to now, or wait until that time passes |
| Login or setup wizard times out on a slow disk | Cold caches | Already tuned: MariaDB table caches, 300 s request timeout (compose.yaml) |

## 8. Disaster recovery (target: back in four hours)

1. Prepare a replacement machine with §1 and §2 up to `docker compose up -d` (skip `create-site`).
2. Copy the latest backup folder from the NAS (or `restic restore latest --target /srv/restore`).
3. Restore:
   ```bash
   docker compose cp /srv/backups/its-erp/daily/<stamp>/. backend:/tmp/restore
   docker compose exec backend bench new-site erp.itsystems.lan --mariadb-user-host-login-scope="%" \
     --db-root-password "$DB_ROOT_PASSWORD" --admin-password "$ADMIN_PASSWORD"
   docker compose exec backend bench --site erp.itsystems.lan restore /tmp/restore/<file>-database.sql.gz \
     --with-public-files /tmp/restore/<file>-files.tar --with-private-files /tmp/restore/<file>-private-files.tar
   docker compose --profile setup run --rm migrate
   ```
4. Point the DNS entry at the new machine. Website requests sent during the outage are waiting on the website and arrive automatically once intake runs.

## 9. Restore test log

| Date | Backup used | Result | By |
| --- | --- | --- | --- |
| | | | |
