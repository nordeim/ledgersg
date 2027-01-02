# GSTA-01 — the F5 box labels: the statutory fact-finding baseline

> **Status:** FACT LANDED (P349, session 703). The delegated GST audit's blocker was "the revised form's effective date not found" — this document establishes it from IRAS's own e-Tax Guide. The **relabel ruling stays the tax owner's**; nothing in the product changed.
> **The report's claim (2027-01-02_1, GSTA-01, Medium):** "Boxes 10–21 follow the pre-revision IRAS form numbering."

## 1. The statutory fact (Verified — from IRAS's own guide)

Source: IRAS e-Tax Guide **"GST: How Do I Prepare My GST Return?"** — the PDF served at `https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_how-do-i-prepare-my-gst-return.pdf`, **published on 29 Dec 2026** (the eleventh edition; downloaded and text-extracted this wave).

- The **box renumbering** rode the guide's **7th edition, 30 Sep 2022** — revision item (xvii): *"Amended Paragraph 6.18 on renumbering of boxes"* — in the same edition that introduced the low-value-goods (LVG) and remote-services box references, whose regime start is **w.e.f. 1 Jan 2023**.
- The **current form** (the 29 Dec 2026 guide, §6) is **15 main boxes with lettered sub-boxes**:

| Current box | Label (the guide's own §6 heading) |
|---|---|
| Box 1 | Total value of standard-rated supplies |
| Box 2 | Total value of zero-rated supplies |
| Box 3 | Total value of exempt supplies |
| Box 4 | Total value of supplies (implied — the guide's §6.4) |
| Box 5 | Total value of taxable purchases |
| Box 6 | Output tax due |
| Box 7 | Input tax and refunds claimed |
| Box 8 | Net GST to be paid to IRAS = (6) – (7) |
| Box 9 | Total value of goods imported under MES/Approved 3PL/… |
| Box 10a | Did you claim for GST you had refunded to tourists? |
| Box 10b | Did you make any bad debt claims and/or refund claims…? |
| Box 10c | Did you make any pre-registration claims? |
| Box 11 | Revenue |
| Box 12 | Did you import services subject to GST under Reverse Charge? |
| Box 13a | Did you operate an electronic marketplace to supply remote services/LVG? |
| Box 13b | Are you a redeliverer or electronic marketplace operator…? |
| Box 14 | Did you supply imported low-value goods that is subject to GST? |
| Box 15a–15d | The Import GST Deferment Scheme (IGDS) section |

So the "pre-revision" numbering LedgerSG carries corresponds to the form IRAS replaced at the **1 Jan 2023 filing periods** — four years ago on the repo's clock. GSTA-01's observation is correct.

## 2. The LedgerSG → current-IRAS mapping (Reasoned — the model's columns vs the guide)

`core.gst_return`'s columns (the F5 compute + filing surface):

| LedgerSG column | LedgerSG's label | The current IRAS box | Confidence |
|---|---|---|---|
| `box1` … `box9` | the standard core (1/2/3/5/6/7/8/9) | **Boxes 1–9 — UNCHANGED** | Certain |
| `box10_tourist_refund` | "Box 10 (tourist refund)" | **Box 10a** | Certain |
| `box11_bad_debt_relief` | "Box 11 (bad-debt relief)" | **Box 10b** | Certain |
| `box12_pre_reg_input_tax` | "Box 12 (pre-registration input tax)" | **Box 10c** | Certain |
| `box13_total_revenue` (+ `document_basis`/`gl_variance`/`out_of_scope` helpers) | the revenue box | **Box 11** | Certain |
| `box14_reverse_charge_supplies` | the reverse-charge box | **Box 12** | Certain |
| `box15_electronic_marketplace` | the marketplace box | **Box 13a** | Certain |
| `box16_lvg_marketplace` | the LVG marketplace box | **Box 13b** (or the marketplace arm of 14) | Needs the tax owner's eye |
| `box17_lvg_own_supply` | the LVG own-supply box | **Box 14** (the own-supply arm) | Needs the tax owner's eye |
| `box19_deferred_import_gst` | the deferred-import box | **Box 15a–15d** (IGDS) | Needs the tax owner's eye |
| `box18_net` / `box18_net_gst_copy` / `box20_total` / `box20_total_tax` / `box21_imports_under_scheme` | internal control totals (the `chk_box18_net`/`chk_box20_total` DB CHECKs) | **Not statutory boxes** — internal filing-control totals; the current form has no 16–21 | Certain (the CHECKs' own comments) |

Boxes 1–9 — the arithmetic core — are **identical** in both numberings. The divergence is confined to the declaration boxes 10–21.

## 3. The ruling question (the tax owner's)

The relabel is a **stored-label + API + UI change** across the F5/F7 surfaces (`gst_return`'s columns keep their names — a rename is a schema rung; the LABELS the serializers and the F5 panel render are the surface). Two shapes:

- **(a) Relabel the presentation layer** — the serializers' labels and the web's F5 panel render the current IRAS numbering (10a/10b/10c/11/12/13a/13b/14/15a–d) while the columns keep their historical names (a mapping constant, one place). No schema change, no data migration; the filed boxes' arithmetic is untouched (the report's own observation: the values are right, the labels are stale).
- **(b) Rename the columns to the current numbering** — a schema rung (the v1.2.110 family), the API field names change (a breaking change for any stored consumer), the historical FILED rows keep their old labels unless migrated.

**The recommendation (this fact-finding's):** **(a)** — the labels are presentation; the arithmetic and the columns' storage semantics are already correct; (b) buys nothing a mapping constant does not, and breaks the API surface for no statutory gain. The 16/17 and 19 mappings (the two "needs the tax owner's eye" rows) should be settled in the same ruling.

**What does NOT change either way:** the F5 computation, the F7 amendment/supersession flow, the filing immutability, the apportionment workings — GSTA-01 is a labelling row, not an arithmetic row.

## 4. Sources

- IRAS e-Tax Guide "GST: How Do I Prepare My GST Return?", published 29 Dec 2026 (the PDF above; the revision history at its final pages: the 7th edition 30 Sep 2022's item (xvii) "Amended Paragraph 6.18 on renumbering of boxes"; the 1 Jan 2023 w.e.f. notes throughout §6).
- `apps/backend/apps/core/models/gst_return.py` (the box columns); `apps/backend/apps/gst/serializers.py` ("Box 10 (tourist refund)" et al.); `database_schema.sql`'s `chk_box18_net`/`chk_box20_total` (the internal control totals' own comments).
