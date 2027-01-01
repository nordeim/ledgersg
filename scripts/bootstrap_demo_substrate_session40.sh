#!/usr/bin/env bash
# Demo substrate bootstrap (idempotent) — mirrors docs/DEPLOYMENT.md §9
# steps 1-5 EXACTLY (P20/X-H1b: the pre-P20 version stopped at step 2,
# which is exactly the gap that made a fresh DB's FIRST e2e run red —
# banking.spec.ts runs second, before any contact-creating spec).
#
# Run this once against the live dev stack before the first
# `npm run test:e2e:full` on a fresh database:
#   bash scripts/bootstrap_demo_substrate_session40.sh [BASE_URL]
#
# Every step is idempotent (reuse what exists), exactly as §9 documents.
set -euo pipefail
BASE="${1:-http://127.0.0.1:8000}"
EMAIL="${E2E_DEMO_EMAIL:-demo@ledgersg.sg}"
PASSWORD="${E2E_DEMO_PASSWORD:-demo1234pass}"

jsonget() { # jsonget <json> <python-expr over d>
  echo "$1" | python3 -c "import json,sys; d=json.load(sys.stdin); print($2)" 2>/dev/null || true
}

# ---- Step 1: the demo user (register → VERIFY → login — the P197 gates) --
# P196 (audit 1's L-1): the calm register never mints tokens. P197
# (the verified-email gates): the login ceremony is verified-gated
# (the state-blind 401), so the idempotent verify step rides BETWEEN
# the register and the login — the single-use token from the real
# delivery channel (the daemonized backend's console log). The resend
# (always-calm, rate-limited) is the fallback for the STANDING demo
# user whose original token died with the log rotation — the same
# idempotent heal for fresh and pre-P197 addresses alike.
body=$(curl -s -X POST "$BASE/api/v1/auth/register/" \
  -H 'Content-Type: application/json' \
  -d "{\"full_name\":\"Demo User\",\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}") || true

# the verify step: grep the LATEST token from the log (the register's
# calm delivery); fall back to the always-calm resend when the log
# carries none (the standing user's expired/rotated token).
BACKEND_LOG="${E2E_BACKEND_LOG:-/tmp/backend.log}"
verify_token() {
  [ -f "$BACKEND_LOG" ] || { echo "None"; return 0; }
  # The console email backend quoted-printable-encodes the link: the
  # '=' of '?token=' lands as '=3D' and long lines soft-break with
  # '=\n'. Normalize BOTH before the extraction — the e2e runner's own
  # tokenFromLog shape (the password-reset spec's normalisation, the
  # rls_smoke P197 twin).
  python3 -c '
import re, sys
raw = open(sys.argv[1], encoding="utf-8", errors="replace").read()
normalized = raw.replace("=3D", "=").replace("=\r\n", "").replace("=\n", "")
tokens = re.findall(r"verify-email\?token=([A-Za-z0-9_-]{20,})", normalized)
print(tokens[-1] if tokens else "None")
' "$BACKEND_LOG"
}
TOKEN=$(verify_token)
confirm_with_token() {
  curl -s -X POST "$BASE/api/v1/auth/verify-email/confirm/" \
    -H 'Content-Type: application/json' \
    -d "{\"token\":\"$1\"}" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("error" not in d and bool(d.get("verified", d.get("email_verified", True))))' 2>/dev/null || echo False
}
CONFIRM_OK=False
# P341: the STANDING, already-verified identity (a re-run against a live
# stack). The register is calm (P196 — no token for an existing address)
# and the resend for a verified address is silent BY DESIGN, so the
# ceremony below can never mint a token for it; a spent token still in
# the log is replayed and refused twice. A successful login is the proof
# the ceremony exists to produce — reuse the identity and skip it.
login_body=$(curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}" || true)
STANDING_TOKEN=$(jsonget "$login_body" 'd.get("tokens",{}).get("access","")')
if [ -n "$STANDING_TOKEN" ] && [ "$STANDING_TOKEN" != "None" ]; then
  CONFIRM_OK=True
fi
if [ "$CONFIRM_OK" != "True" ] && [ -n "$TOKEN" ] && [ "$TOKEN" != "None" ]; then
  CONFIRM_OK=$(confirm_with_token "$TOKEN")
fi
if [ "$CONFIRM_OK" != "True" ]; then
  # the STANDING-user heal: the logged token is expired (the 24h TTL
  # died with an earlier log rotation) — the always-calm resend mints a
  # fresh single-use token for the existing account.
  curl -s -X POST "$BASE/api/v1/auth/verify-email/" \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"$EMAIL\"}" > /dev/null || true
  sleep 1
  TOKEN=$(verify_token)
  [ -n "$TOKEN" ] && [ "$TOKEN" != "None" ] || { echo "FAIL: no verification token in $BACKEND_LOG (register + resend both silent)"; exit 1; }
  CONFIRM_OK=$(confirm_with_token "$TOKEN")
fi
if [ "$CONFIRM_OK" != "True" ]; then
  echo "FAIL: the verification confirm was rejected twice — no live token"
  exit 1
fi
echo "[substrate] step 1a — email verified"

body=$(curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}")
TOKEN=$(jsonget "$body" 'd.get("tokens",{}).get("access","")')
[ -n "$TOKEN" ] && [ "$TOKEN" != "None" ] || { echo "FAIL: no token"; exit 1; }
echo "[substrate] step 1 — user OK"

# ---- Step 2: the demo org (reuse if exists; seeds CoA + fiscal + tax) --
# P21/BE-M6: the list envelope is unified — every list speaks
# {results, count} (the dual-shape fallback is retired).
ORGS=$(curl -s "$BASE/api/v1/organisations/" -H "Authorization: Bearer $TOKEN")
ORG_ID=$(jsonget "$ORGS" '((d.get("results") or [{}])[0].get("id", ""))')
if [ -z "$ORG_ID" ] || [ "$ORG_ID" = "None" ]; then
  ORG_ID=$(jsonget "$(curl -s -X POST "$BASE/api/v1/organisations/" \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    -d '{"name":"Ledger Demo Pte Ltd","uen":"'"${E2E_DEMO_UEN:-202612345D}"'","entity_type":"PRIVATE_LIMITED","gst_registered":true,"gst_reg_number":"M9034567K","gst_reg_date":"2026-01-01","fy_start_month":1,"base_currency":"SGD"}')" \
    'd.get("id") or d.get("organisation",{}).get("id","")')
fi
# P310/E2: land the org's supplier address unconditionally AFTER the
# create/reuse — idempotent by value, on BOTH paths. The Organisation
# CreateSerializer takes no address fields (they are UPDATE-only — a
# create payload field is the accepted-then-dropped silent no-op class),
# so the PATCH is the seam: the full-tax-invoice approve gate (total
# incl. GST over S$1,000 requires the supplier's address) must find it
# already landed, else the substrate's own invoice approve fails the
# typed 400 (observed live at the wave's e2e certification run).
ORG_ADDRESS='"address_line_1":"1 Raffles Place","address_line_2":"Tower 2, #04-01","city":"Singapore","postal_code":"048618","country":"SG"'
curl -s -X PATCH "$BASE/api/v1/$ORG_ID/" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d "{$ORG_ADDRESS}" > /dev/null
[ -n "$ORG_ID" ] && [ "$ORG_ID" != "None" ] || { echo "FAIL: no org"; exit 1; }
echo "[substrate] step 2 — org OK ($ORG_ID)"
AUTH=(-H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json')
API="$BASE/api/v1/$ORG_ID"

# ---- Step 3: a contact with a truthful profile (the P11 prefill surface) -
CONTACTS=$(curl -s "$API/invoicing/contacts/" -H "Authorization: Bearer $TOKEN")
CONTACT_ID=$(jsonget "$CONTACTS" '(d.get("results") or [])[0]["id"] if (d.get("results") or []) else ""')
if [ -z "$CONTACT_ID" ] || [ "$CONTACT_ID" = "None" ]; then
  CONTACT_ID=$(jsonget "$(curl -s -X POST "$API/invoicing/contacts/" \
    "${AUTH[@]}" \
    -d '{"name":"Demo Trading Pte Ltd","contact_type":"CUSTOMER","email":"billing@demotrading.example.sg","uen":"519234567K","address_line_1":"1 Raffles Place","city":"Singapore","country":"SG"}')" \
    'd.get("id","")')
fi
[ -n "$CONTACT_ID" ] && [ "$CONTACT_ID" != "None" ] || { echo "FAIL: no contact"; exit 1; }
# PATCH the detail with the truthful profile (the edit dialog prefills from DETAIL).
# P50/TOOLING-P50-M4: the PATCH goes loud — the pre-P50 `> /dev/null || true`
# mask let a rejected profile PATCH silently strip the P11 prefill substrate
# (the uen/gst_reg_number/peppol_id the edit dialog prefills from DETAIL).
# P50/TOOLING-P50-M5 (caught by the M4 hardening on its FIRST executed run):
# the pre-P50 payload's peppol_id "019234:Demo Trading Pte Ltd" was NEVER
# valid — the validator accepts the schemes 0195/0088/0060/9901
# (contact_service.py:_validate_peppol_id) — so the PATCH 400'd on EVERY
# run since the payload was written and the §9 step-3 "truthful profile"
# (gst_reg_number + peppol_id) NEVER landed on any fresh host; the p11
# contacts spec never noticed because it PATCHes its own valid values over
# the same contact. The identifier is now the contact's own UEN in the
# documented 0195 scheme:identifier form.
# P129: the address rides the profile PATCH too — a pre-P129 contact
# (minted without one) is healed on the idempotent re-run, so the
# canonical contact satisfies the full tax-invoice gate above S$1,000.
PATCH_BODY=$(curl -s -X PATCH "$API/invoicing/contacts/$CONTACT_ID/" "${AUTH[@]}" \
  -d '{"uen":"519234567K","gst_reg_number":"M9123456X","peppol_id":"0195:519234567K","address_line_1":"1 Raffles Place","city":"Singapore","country":"SG"}')
PATCH_ID=$(jsonget "$PATCH_BODY" 'd.get("id","")')
if [ -z "$PATCH_ID" ] || [ "$PATCH_ID" = "None" ]; then
  echo "FAIL: contact profile PATCH rejected — $PATCH_BODY"
  exit 1
fi
echo "[substrate] step 3 — contact OK ($CONTACT_ID)"

# ---- Step 3b: the canonical bank account (P75/TOOLING-P75-M2) -----------
# The canonical story carries exactly ONE bank account — "Demo Operating"
# on the seeded 1100 bank GL. Pre-P75 the demo org carried NONE: the
# p47/p48 probes' bank-account dependency (bankAccounts.results[0]) was
# satisfied only by un-reset e2e mints (an undocumented cross-tool
# dependency on un-reset state — executed RED: with the canonical
# bank-account-free state both probes exit 1). The compactor's P75 fix
# collects every NON-"Demo Operating" account; this step makes the
# canonical one (create-or-reuse, the same idempotence as every other
# substrate row).
BANK_GL_ID=$(jsonget "$(curl -s "$API/accounts/?is_bank=true" -H "Authorization: Bearer $TOKEN")" \
  'next((a["id"] for a in (d.get("results") or [])), "")')
if [ -z "$BANK_GL_ID" ] || [ "$BANK_GL_ID" = "None" ]; then
  echo "FAIL: no bank GL account (is_bank=true) — the CoA seed is incomplete"
  exit 1
fi
BANK_LIST_JSON=$(curl -s "$API/banking/bank-accounts/?is_active=true" -H "Authorization: Bearer $TOKEN")
DEMO_BANK_ID=$(jsonget "$BANK_LIST_JSON" \
  'next((a["id"] for a in (d.get("results") or []) if a.get("account_name")=="Demo Operating"), "")')
if [ -z "$DEMO_BANK_ID" ] || [ "$DEMO_BANK_ID" = "None" ]; then
  BANK_BODY=$(curl -s -X POST "$API/banking/bank-accounts/" "${AUTH[@]}" \
    -d "{\"account_name\":\"Demo Operating\",\"bank_name\":\"Development Bank\",\"account_number\":\"0011-223344\",\"currency\":\"SGD\",\"gl_account\":\"$BANK_GL_ID\"}")
  DEMO_BANK_ID=$(jsonget "$BANK_BODY" 'd.get("id","")')
  if [ -z "$DEMO_BANK_ID" ] || [ "$DEMO_BANK_ID" = "None" ]; then
    echo "FAIL: the canonical bank-account creation was rejected — $BANK_BODY"
    exit 1
  fi
  echo "[substrate] step 3b — bank account OK ($DEMO_BANK_ID, created)"
else
  echo "[substrate] step 3b — bank account OK (reused: Demo Operating)"
fi

# ---- Step 4: one invoice + one credit note, both APPROVED (journal posted)
REVENUE_ID=$(jsonget "$(curl -s "$API/accounts/?is_active=true" -H "Authorization: Bearer $TOKEN")" \
  'next((a["id"] for a in (d.get("results") or []) if a["code"]=="4100" and a["account_type"]=="REVENUE"), "")')
[ -n "$REVENUE_ID" ] && [ "$REVENUE_ID" != "None" ] || { echo "WARN: no 4100 revenue account — skipping step 4"; REVENUE_ID=""; }

# P25/E2E-M1: the line serializer REQUIRES tax_code_id (P14/M-4's bounded
# InvoiceLineCreateSerializer) — the pre-P25 step 4a/4b POSTs omitted it,
# failed silently (the `|| true` guards), and printed "invoice OK ()" with
# an EMPTY id: the substrate's own invoice/credit-note never landed on a
# fresh host, masked only by the self-sufficient e2e specs. The SR tax
# code rides every line now, and a failed creation is LOUD (exit 1).
TAX_CODE_ID=""
if [ -n "$REVENUE_ID" ]; then
  TAX_CODE_ID=$(jsonget "$(curl -s "$API/gst/tax-codes/?is_active=true" -H "Authorization: Bearer $TOKEN")" \
    'next((t["id"] for t in (d.get("results") or []) if t["code"]=="SR" and t["rate"]=="0.0900"), "")')
  [ -n "$TAX_CODE_ID" ] && [ "$TAX_CODE_ID" != "None" ] || { echo "FAIL: no SR tax code — the org seed is incomplete"; exit 1; }
fi

if [ -n "$REVENUE_ID" ]; then
  # The credit note requires a related SALES_INVOICE — create one if none
  # exists (idempotent reuse otherwise). P49/TOOLING-P49-M1: the filter
  # param is `type` — the documents view reads query_params.get("type")
  # (the API guide's documented contract); the pre-P49 `document_type=`
  # was silently ignored, so this reuse query could hand back a QUOTE or
  # any newest APPROVED row (the list orders by -issue_date), and the
  # CN_COUNT guard below counted ALL documents — on a fresh host 13 ≠ 0
  # — so the CN-creation block was skipped entirely and the demo
  # substrate shipped WITHOUT its APPROVED credit note (the p11 e2e trio
  # then failed: 45/48 on every cold start).
  #
  # P50/TOOLING-P50-M2 (the registered INFO-49-1, executed): the pick is
  # CAP-AWARE — the backend's P14/H-4 cumulative cap (document_service.py:
  # already_credited + this_total <= original.total_incl, where
  # already_credited sums the NON-VOID credit notes against the original)
  # means the original must carry >= 218.00 of headroom for the substrate
  # note (200.00 + SR 9%). The pre-P50 pick was simply the NEWEST APPROVED
  # invoice — executed on the base tree: with an old 1000.00 invoice and a
  # new 100.00 one, the pick handed the NEW one to the credit note and the
  # creation died on the cap (400 "Cumulative credit (218.00) exceeds the
  # original invoice total (109.00)") while the old invoice carried
  # 1090.00 of headroom. The pick now walks the APPROVED list in order and
  # takes the first row with real headroom; when nothing qualifies, the
  # fresh-invoice branch below creates one (the recovery is total).
  #
  # P50/TOOLING-P50-M3 rides the same pick: the chosen row's own
  # contact_id is the credit note's contact (the P14/H-4 same-contact
  # rule — the E2E-P49-M2 fix mirrored). The pre-P50 script passed
  # contacts.results[0], which 400s whenever the picked invoice belongs
  # to another contact — executed on the base tree: 400 "The credit note
  # contact must match the original invoice's contact."
  # P52/E2E-P52-M1 (the registered INFO-51-1, closed): both pick
  # queries are UNBOUNDED — the additive full-set mode (no `limit` param
  # returns the COMPLETE filtered set). The P50 form carried
  # `limit=100` on both, and a bounded fetch is a guard over a SUBSET of
  # the state: the credited map missed the oldest CNs beyond the bound
  # and the pick overrated the headroom — executed on the base tree: a
  # 101-CN org's invoice passed the border predicate (1090 - 872 = 218
  # >= 218) while its 101st credit (218.00, row 101, beyond the bound)
  # made the real headroom 0, and the script's CN creation died 400
  # "Cumulative credit (1308.00) exceeds the original invoice total
  # (1090.00)" — exit 1, the recovery contract broken on that state. The
  # drift direction is the same class: a QUALIFYING invoice beyond the
  # bound is missed as surely as a credited-out one, and the
  # fresh-invoice fallback mints per run (the P46 mint-forever class).
  INVOICES_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_INVOICE&status=APPROVED" -H "Authorization: Bearer $TOKEN")
  CNS_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_CREDIT_NOTE" -H "Authorization: Bearer $TOKEN")
  PICK_JSON=$(INVOICES_JSON="$INVOICES_JSON" CNS_JSON="$CNS_JSON" python3 -c '
import json, os
from decimal import Decimal
try:
    inv = (json.loads(os.environ["INVOICES_JSON"]) or {}).get("results") or []
    cns = (json.loads(os.environ["CNS_JSON"]) or {}).get("results") or []
except Exception as e:
    raise SystemExit("documents list query not JSON (%s): %s... %s..." % (
        e, os.environ["INVOICES_JSON"][:200], os.environ["CNS_JSON"][:200]))
credited = {}
for c in cns:
    if c.get("status") == "VOID":
        continue  # the P14/H-4 cap counts non-VOID credit notes only
    rid = c.get("related_document_id")
    if rid:
        credited[rid] = credited.get(rid, Decimal("0")) + Decimal(str(c.get("total_incl") or "0"))
for d in inv:
    head = Decimal(str(d.get("total_incl") or "0")) - credited.get(d.get("id"), Decimal("0"))
    if head >= Decimal("218.00"):
        print(json.dumps({"id": d["id"], "contact_id": d.get("contact_id") or ""}))
        break
')
  INVOICE_ID=$(jsonget "$PICK_JSON" 'd.get("id","")')
  INVOICE_CONTACT_ID=$(jsonget "$PICK_JSON" 'd.get("contact_id","")')
  INVOICE_SRC="reused (cap-aware pick)"
  if [ -z "$INVOICE_ID" ] || [ "$INVOICE_ID" = "None" ]; then
    # Pick an open fiscal-period issue date: the org's fiscal year start.
    ISSUE_DATE=$(jsonget "$(curl -s "$API/fiscal-years/" -H "Authorization: Bearer $TOKEN")" \
      '(d.get("results") or [{}])[0].get("start_date","")')
    [ -n "$ISSUE_DATE" ] && [ "$ISSUE_DATE" != "None" ] || ISSUE_DATE="2026-01-15"
    INVOICE_BODY=$(curl -s -X POST "$API/invoicing/documents/" "${AUTH[@]}" \
      -d "{\"document_type\":\"SALES_INVOICE\",\"contact_id\":\"$CONTACT_ID\",\"issue_date\":\"$ISSUE_DATE\",\"due_date\":\"$ISSUE_DATE\",\"currency\":\"SGD\",\"lines\":[{\"account_id\":\"$REVENUE_ID\",\"description\":\"Demo substrate invoice\",\"quantity\":1,\"unit_price\":\"1000.00\",\"tax_code_id\":\"$TAX_CODE_ID\"}]}")
    INVOICE_ID=$(jsonget "$INVOICE_BODY" 'd.get("id","")')
    if [ -z "$INVOICE_ID" ] || [ "$INVOICE_ID" = "None" ]; then
      echo "FAIL: substrate invoice creation rejected — $INVOICE_BODY"
      exit 1
    fi
    # P50/TOOLING-P50-M4: the approve goes loud — the pre-P50
    # `> /dev/null || true` mask let a rejected approve leave the
    # substrate invoice DRAFT (the contract is an APPROVED invoice),
    # handing the credit-note creation a broken original.
    INVOICE_APPROVE_BODY=$(curl -s -X POST "$API/invoicing/documents/$INVOICE_ID/approve/" "${AUTH[@]}" -d '{}')
    INVOICE_APPROVE_STATUS=$(jsonget "$INVOICE_APPROVE_BODY" 'd.get("status","")')
    if [ "$INVOICE_APPROVE_STATUS" != "APPROVED" ]; then
      echo "FAIL: substrate invoice approve rejected — $INVOICE_APPROVE_BODY"
      exit 1
    fi
    INVOICE_CONTACT_ID="$CONTACT_ID"
    INVOICE_SRC="created"
  fi
  echo "[substrate] step 4a — invoice OK ($INVOICE_ID, $INVOICE_SRC)"
  # The credit note (only if no APPROVED one exists — P11's linkage
  # contract). P49: `type` (the contract) + the P25 loud-failure convention
  # — the pre-P49 CN POST's `> /dev/null || true` mask is exactly the class
  # the P25 fix closed for the invoice: a rejected creation printed
  # "credit note OK" while nothing landed. The response body is now
  # captured and a rejection exits 1.
  #
  # P50/TOOLING-P50-M1: the guard speaks the SUBSTRATE CONTRACT — it
  # counts APPROVED credit notes (`?type=SALES_CREDIT_NOTE&status=
  # APPROVED`, the exact DEPLOYMENT §11 assertion), never "any credit
  # note". The pre-P50 guard counted every row of any status: executed on
  # the base tree, an org whose only credit note was VOID re-ran the
  # script to a GREEN "reused: 1 existing" echo while ZERO APPROVED
  # credit notes existed — the P49 mask class through a different
  # predicate (a guard counting a SUPERSET of the contract's predicate is
  # a green echo over a broken state). A non-numeric count (a failed or
  # malformed list response — the jsonget `|| true` empty-string path)
  # is loud too: it previously satisfied the else-branch's reuse echo.
  CN_LIST_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED" -H "Authorization: Bearer $TOKEN")
  CN_COUNT=$(jsonget "$CN_LIST_JSON" 'len(d.get("results") or [])')
  case "$CN_COUNT" in
    ""|*[!0-9]*)
      echo "FAIL: the APPROVED credit-note count query returned no number — $CN_LIST_JSON"
      exit 1
      ;;
  esac
  if [ "$CN_COUNT" = "0" ]; then
    ISSUE_DATE=$(jsonget "$(curl -s "$API/invoicing/documents/$INVOICE_ID/" -H "Authorization: Bearer $TOKEN")" 'd.get("issue_date","")')
    [ -n "$ISSUE_DATE" ] && [ "$ISSUE_DATE" != "None" ] || ISSUE_DATE="2026-01-20"
    # P50/TOOLING-P50-M3: the CN's contact is the PICKED INVOICE's own
    # contact ($INVOICE_CONTACT_ID — the P14/H-4 same-contact rule),
    # never contacts.results[0]: on an accumulated substrate the picked
    # invoice may belong to another spec's contact, and the pre-P50
    # pairing 400'd (executed: "The credit note contact must match the
    # original invoice's contact.").
    CN_BODY=$(curl -s -X POST "$API/invoicing/documents/" "${AUTH[@]}" \
      -d "{\"document_type\":\"SALES_CREDIT_NOTE\",\"contact_id\":\"$INVOICE_CONTACT_ID\",\"issue_date\":\"$ISSUE_DATE\",\"due_date\":\"$ISSUE_DATE\",\"currency\":\"SGD\",\"related_document_id\":\"$INVOICE_ID\",\"lines\":[{\"account_id\":\"$REVENUE_ID\",\"description\":\"Demo substrate credit note\",\"quantity\":1,\"unit_price\":\"200.00\",\"tax_code_id\":\"$TAX_CODE_ID\"}]}")
    CN_CREATED_ID=$(jsonget "$CN_BODY" 'd.get("id","")')
    if [ -z "$CN_CREATED_ID" ] || [ "$CN_CREATED_ID" = "None" ]; then
      echo "FAIL: substrate credit-note creation rejected — $CN_BODY"
      exit 1
    fi
    CN_APPROVE_BODY=$(curl -s -X POST "$API/invoicing/documents/$CN_CREATED_ID/approve/" "${AUTH[@]}" -d '{}')
    CN_STATUS=$(jsonget "$CN_APPROVE_BODY" 'd.get("status","")')
    if [ "$CN_STATUS" != "APPROVED" ]; then
      echo "FAIL: substrate credit-note approve rejected — $CN_APPROVE_BODY"
      exit 1
    fi
    echo "[substrate] step 4b — credit note OK ($CN_CREATED_ID, APPROVED)"
  else
    echo "[substrate] step 4b — credit note OK (reused: $CN_COUNT APPROVED)"
  fi
fi

# ---- Step 4c: the pagination fodder top-up (P25/E2E-M1) -----------------
# The P24 ledger e2e spec pages the demo org's journal lines — its
# documented substrate claim is "36+ journal lines from the §9 bootstrap",
# but a fresh bootstrap posts only ~6 (one invoice + one credit note);
# the 36 the P24 session relied on had ACCUMULATED across prior sessions'
# e2e runs and never existed on a fresh host (the first-run truth broke:
# 40P/1F/1S instead of 42/42). The void spec has the same shape of
# dependency — it needs a VOIDABLE document to survive the banking
# spec's per-run settlement. Top the org up to a deterministic stock:
#   - >= 36 ledger lines (a full 20-row page 1 + a live page 2)
#   - >= 4 APPROVED invoices (the durable voidable stock)
# Each fodder invoice posts 3 lines (DR AR / CR revenue / CR GST at SR);
# the loop re-queries the ledger count every iteration (no assumed
# arithmetic) and is idempotent — a re-run at target creates nothing.
FODDER_TARGET_LINES=36
FODDER_TARGET_APPROVED=4
FODDER_MAX=12
FODDER_N=0
ledger_count() {
  jsonget "$(curl -s "$API/journal-entries/ledger/?limit=1" -H "Authorization: Bearer $TOKEN")" 'd.get("count", 0)'
}
approved_count() {
  # P49/TOOLING-P49-M1: `type` — the contract (the pre-P49 param was
  # ignored and counted every APPROVED document of any type).
  jsonget "$(curl -s "$API/invoicing/documents/?type=SALES_INVOICE&status=APPROVED" -H "Authorization: Bearer $TOKEN")" 'len(d.get("results") or [])'
}
if [ -n "$REVENUE_ID" ]; then
  while { [ "$(ledger_count)" -lt "$FODDER_TARGET_LINES" ] || [ "$(approved_count)" -lt "$FODDER_TARGET_APPROVED" ]; } && [ "$FODDER_N" -lt "$FODDER_MAX" ]; do
    FODDER_N=$((FODDER_N + 1))
    ISSUE_DATE=$(jsonget "$(curl -s "$API/fiscal-years/" -H "Authorization: Bearer $TOKEN")" \
      '(d.get("results") or [{}])[0].get("start_date","")')
    [ -n "$ISSUE_DATE" ] && [ "$ISSUE_DATE" != "None" ] || ISSUE_DATE="2026-01-10"
    # P50/TOOLING-P50-M4: the fodder create + approve go loud — the
    # pre-P50 masks let a rejected creation/approve silently deplete the
    # pagination/voidable stock, the count echo revealing the shortfall
    # only after the loop exhausted its budget.
    FODDER_BODY=$(curl -s -X POST "$API/invoicing/documents/" "${AUTH[@]}" \
      -d "{\"document_type\":\"SALES_INVOICE\",\"contact_id\":\"$CONTACT_ID\",\"issue_date\":\"$ISSUE_DATE\",\"due_date\":\"$ISSUE_DATE\",\"currency\":\"SGD\",\"reference\":\"SUBSTRATE-PAGE-$FODDER_N\",\"lines\":[{\"account_id\":\"$REVENUE_ID\",\"description\":\"Demo substrate pagination fodder $FODDER_N\",\"quantity\":1,\"unit_price\":\"50.00\",\"tax_code_id\":\"$TAX_CODE_ID\"}]}")
    FODDER_ID=$(jsonget "$FODDER_BODY" 'd.get("id","")')
    if [ -z "$FODDER_ID" ] || [ "$FODDER_ID" = "None" ]; then
      echo "FAIL: fodder invoice $FODDER_N creation rejected — $FODDER_BODY"
      exit 1
    fi
    FODDER_APPROVE_BODY=$(curl -s -X POST "$API/invoicing/documents/$FODDER_ID/approve/" "${AUTH[@]}" -d '{}')
    FODDER_APPROVE_STATUS=$(jsonget "$FODDER_APPROVE_BODY" 'd.get("status","")')
    if [ "$FODDER_APPROVE_STATUS" != "APPROVED" ]; then
      echo "FAIL: fodder invoice $FODDER_N approve rejected — $FODDER_APPROVE_BODY"
      exit 1
    fi
  done
fi
echo "[substrate] step 4c — pagination fodder OK (ledger lines: $(ledger_count), approved invoices: $(approved_count))"

# ---- Step 5: compute an F5 return (the F5 truth substrate) --------------
# P50/TOOLING-P50-M4: the count guard is numeric-loud and the compute
# asserts its COMPUTED status — the pre-P50 masks (`|| true` on the
# compute; the empty-count skip) let a failed compute or a malformed
# list response echo "F5 return OK" over an uncomputed substrate.
RETURNS_JSON=$(curl -s "$API/gst/returns/" -H "Authorization: Bearer $TOKEN")
RETURN_COUNT=$(jsonget "$RETURNS_JSON" 'len(d.get("results") or [])')
case "$RETURN_COUNT" in
  ""|*[!0-9]*)
    echo "FAIL: the GST-returns count query returned no number — $RETURNS_JSON"
    exit 1
    ;;
esac
if [ "$RETURN_COUNT" = "0" ]; then
  # P193 in-step re-aim (report 1's H-1 / report 2's H-02): the F5
  # frequency binding — the org's own gst_filing_frequency (QUARTERLY
  # at creation) is THE pattern, so the substrate org is aligned to
  # MONTHLY through the settings PATCH before the monthly window
  # create (the rls_smoke re-aim's own shape; the F5 truth substrate
  # keeps its deterministic 2026-01 monthly window).
  SETTINGS_BODY=$(curl -s -X PATCH "$API/settings/" "${AUTH[@]}" \
    -H "Content-Type: application/json" \
    -d '{"gst_filing_frequency":"MONTHLY"}')
  SETTINGS_OK=$(jsonget "$SETTINGS_BODY" '"gst_filing_frequency" in (d.get("updated_fields") or []) if isinstance(d, dict) else False')
  if [ "$SETTINGS_OK" != "True" ]; then
    echo "FAIL: the org's frequency re-aim to MONTHLY was rejected — $SETTINGS_BODY"
    exit 1
  fi
  # P50/TOOLING-P50-M6 (caught by the M4 hardening): the return-creation
  # response is the LIST envelope {message, count, results[]} — the
  # pre-P50 `d.get("id","")` on it was ALWAYS empty, so the compute below
  # never ran and the §9 step-5 "compute an F5 return" was silently false
  # on every fresh host (the return stayed DRAFT; no spec depended on it,
  # so nothing failed). The id rides results[0].
  RETURN_BODY=$(curl -s -X POST "$API/gst/returns/" "${AUTH[@]}" \
    -d '{"filing_frequency":"MONTHLY","start_date":"2026-01-01","periods":1}')
  RETURN_ID=$(jsonget "$RETURN_BODY" '(d.get("results") or [{}])[0].get("id","")')
  if [ -z "$RETURN_ID" ] || [ "$RETURN_ID" = "None" ]; then
    echo "FAIL: F5 return creation rejected or carried no id — $RETURN_BODY"
    exit 1
  fi
  COMPUTE_BODY=$(curl -s -X POST "$API/gst/returns/$RETURN_ID/?force=true" "${AUTH[@]}" -d '{}')
  COMPUTE_STATUS=$(jsonget "$COMPUTE_BODY" 'd.get("status","")')
  if [ "$COMPUTE_STATUS" != "COMPUTED" ]; then
    echo "FAIL: F5 compute rejected — $COMPUTE_BODY"
    exit 1
  fi
else
  # P99: a pre-existing DRAFT return (the residue of an interrupted run —
  # the P50 comment's own false-OK class: the count guard echoes "F5 return
  # OK" over an uncomputed substrate) is COMPUTED here, not skipped.
  EXISTING_ID=$(jsonget "$RETURNS_JSON" '(d.get("results") or [{}])[0].get("id","")')
  EXISTING_STATUS=$(jsonget "$RETURNS_JSON" '(d.get("results") or [{}])[0].get("status","")')
  if [ "$EXISTING_STATUS" = "DRAFT" ] && [ -n "$EXISTING_ID" ] && [ "$EXISTING_ID" != "None" ]; then
    COMPUTE_BODY=$(curl -s -X POST "$API/gst/returns/$EXISTING_ID/?force=true" "${AUTH[@]}" -d '{}')
    COMPUTE_STATUS=$(jsonget "$COMPUTE_BODY" 'd.get("status","")')
    if [ "$COMPUTE_STATUS" != "COMPUTED" ]; then
      echo "FAIL: F5 compute rejected (pre-existing DRAFT return $EXISTING_ID) — $COMPUTE_BODY"
      exit 1
    fi
  fi
fi
echo "[substrate] step 5 — F5 return OK"

echo "[substrate] complete — the first e2e:full run has its data."
echo "$TOKEN" > /tmp/ledgersg-demo-token
echo "$ORG_ID" > /tmp/ledgersg-demo-org
