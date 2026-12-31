#!/bin/sh
# نشر الموقع: البوابة الأول، والنشر بعدها. لو البوابة فشلت مفيش نشر خالص.
# الاستخدام: CLOUDFLARE_API_TOKEN=... sh scripts/deploy_site.sh
set -e
cd "$(dirname "$0")/.."
python3 scripts/link_gate.py site
npx --yes wrangler@4.176.0 pages deploy site \
  --project-name=takhfidaty --branch=main --commit-dirty=true
