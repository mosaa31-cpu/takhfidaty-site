#!/usr/bin/env bash
# Deploy the patched deals Worker. Run only after Ahmed approves the screens.
set -euo pipefail
cd /workspace/deals
T=$(cat /home/sandbox/.vault/cloudflare-api-token-amazon-eg-tracker-deploy-9e0d75/password)
A=508ac8497e03ddf1cb63123a0061a856
S=amazon-eg-price-tracker
API="https://api.cloudflare.com/client/v4/accounts/$A/workers/scripts/$S"
H="Authorization: Bearer $T"

MODE="${1:-dry}"

# Build metadata from the live settings so no binding is lost; secrets are kept as-is.
curl -s -H "$H" "$API/settings" > settings.json
jq -c '{main_module:"index.js", compatibility_date:.result.compatibility_date,
        compatibility_flags:(.result.compatibility_flags // []),
        keep_bindings:["secret_text"],
        bindings:[.result.bindings[] | select(.type!="secret_text")]}' settings.json > metadata.json

echo "bindings kept: $(jq '[.bindings[]] | length' metadata.json) non-secret, $(jq '[.result.bindings[] | select(.type=="secret_text")] | length' settings.json) secret"
jq -r '.bindings[] | "  \(.type)\t\(.name)"' metadata.json

if [ "$MODE" != "go" ]; then
  echo "DRY RUN only. Re-run with: bash deploy.sh go"
  exit 0
fi

node --check index_patched.js
echo "uploading…"
curl -s -X PUT "$API" -H "$H" \
  -F "metadata=@metadata.json;type=application/json" \
  -F "index.js=@build/index.js;type=application/javascript+module" \
  > upload.json
jq -c '{success, errors, result: (.result | {id, modified_on})}' upload.json
