import re

SCHEMA = "/home/project/Ledger-SG/apps/backend/database_schema.sql"
sql = open(SCHEMA).read()


def extract_function(header_start: str, label: str) -> str:
    start = sql.index(header_start)
    # dollar-quote tag: find opening $tag$ after the header's AS
    m = re.search(r"\$([A-Za-z_]*)\$", sql[start:start + 4000])
    assert m, label
    tag = "$" + m.group(1) + "$"
    end = sql.index(tag + ";", start + m.end())
    block = sql[start:end + len(tag) + 1]
    return block


def extract_comment(signature: str, label: str) -> str:
    start = sql.index(signature)
    end = sql.index("';", start) + 2
    return sql[start:end]


# --- rung 66: resolver function + comment + EXECUTE pair ---
resolver = extract_function(
    "CREATE OR REPLACE FUNCTION core.resolve_enforced_mfa_bindings(",
    "resolver",
)
resolver_comment = extract_comment(
    "COMMENT ON FUNCTION core.resolve_enforced_mfa_bindings", "resolver comment"
)
grant_start = sql.index("REVOKE EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)")
grant_end = sql.index(";", sql.index("GRANT EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)")) + 1
grant_pair = sql[grant_start:grant_end]

rung66 = (
    "-- rung v1.2.66 (P220): resolver GUC-binding + EXECUTE hygiene\n"
    + resolver + "\n\n" + resolver_comment + "\n\n" + grant_pair + "\n"
)

# --- rung 67: columns + CHECK + append_event + vocab ---
cols = (
    "ALTER TABLE core.organisation ADD COLUMN igds_approval_reference VARCHAR(100);\n"
    "ALTER TABLE core.organisation ADD COLUMN igds_approval_date DATE;\n"
    "ALTER TABLE core.organisation ADD COLUMN igds_attestation_text VARCHAR(500);\n"
)
chk_start = sql.index("ADD CONSTRAINT chk_igds_evidence")
chk_end = sql.index("NOT VALID;", chk_start) + len("NOT VALID;")
check = "ALTER TABLE core.organisation\n    " + sql[chk_start:chk_end] + "\n"

append_fn = extract_function("CREATE OR REPLACE FUNCTION audit.append_event(", "append_event")
try:
    append_comment = extract_comment("COMMENT ON FUNCTION audit.append_event", "append comment")
except ValueError:
    append_comment = ""

# vocab blocks: gate's own regex; pick the block(s) with the full 39-word set
blocks = re.findall(r"action IN \((.*?)\)\)", sql, re.S)
word_re = re.compile(r"'([^']+)'")
infos = []
for i, b in enumerate(blocks):
    words = word_re.findall(b)
    infos.append((i, len(words), "IGDS_APPROVAL_DECLARED" in words, "IGDS_APPROVAL_WITHDRAWN" in words))
print("vocab blocks (idx, words, declared, withdrawn):")
for info in infos:
    print(" ", info)

full = [b for b in blocks if len(word_re.findall(b)) == 39]
assert full, "no 39-word vocab block found"
words39 = word_re.findall(full[-1])
assert len(set(words39)) == 39, "39-word block has duplicates"
assert "IGDS_APPROVAL_DECLARED" in words39 and "IGDS_APPROVAL_WITHDRAWN" in words39
assert "MFA_DEVICE_LOCKED" in words39 and "MFA_DEVICE_OPERATOR_UNLOCK" in words39
word_list = ",\n        ".join(f"'{w}'" for w in words39)
vocab_apply = (
    "ALTER TABLE audit.event_log DROP CONSTRAINT chk_event_log_action;\n"
    "ALTER TABLE audit.event_log ADD CONSTRAINT chk_event_log_action "
    "CHECK (action IN (\n        " + word_list + "\n    ));\n"
)

rung67 = (
    "-- rung v1.2.67 (P221): IGDS evidence triple + append_event + vocab\n"
    + cols + "\n" + check + "\n" + append_fn + "\n\n"
    + (append_comment + "\n\n" if append_comment else "")
    + vocab_apply
)

open("/tmp/opencode/rung66.sql", "w").write(rung66)
open("/tmp/opencode/rung67.sql", "w").write(rung67)

print("\nresolver head:", resolver.splitlines()[0])
print("resolver tail:", resolver.rstrip().splitlines()[-1])
print("resolver comment words:", len(resolver_comment.split()))
print("grant pair:", grant_pair.replace("\n", " ")[:160])
print("check:", check.replace("\n", " ")[:160])
print("append head:", append_fn.splitlines()[0])
print("append tail:", append_fn.rstrip().splitlines()[-1])
print("append chars:", len(append_fn), "| comment present:", bool(append_comment))
print("vocab words:", len(words39))
print("rung66 bytes:", len(rung66), "| rung67 bytes:", len(rung67))
