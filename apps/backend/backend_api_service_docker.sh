#!/bin/bash

# ============================================================================
# LedgerSG Backend Contained-Stack Orchestrator (Docker Compose)
# ============================================================================
# Purpose : boot, verify and manage the CONTAINED backend environment —
#           PostgreSQL (ledgersg_dev + test_ledgersg_dev) + Redis + the
#           Django API + the celery serving pair (worker + beat, P94),
#           per apps/backend/docker-compose.yml — for AI agents and
#           operators that interact with the API directly (the frontend
#           apps/web is deliberately excluded).
# Version : 2.54.0 (2026-12-31 — P337, the contained stack's WebAuthn
#            posture, a HARDENING wave [no schema rung; the census
#            HOLDS 48/158]: the compose anchor defaults
#            WEBAUTHN_CONTAINED_LOOPBACK to 1 (the loopback-contained
#            passkey posture), but LEDGERSG_DOCKER_API_BIND=0.0.0.0 can
#            publish the api beyond the loopback — a browser would then
#            register and verify passkeys against the dev RP pair, the
#            exact refusal the flag waves through. The boot path
#            (`up` — and `onboard`, `reinit`, `update`, the other
#            `compose_cmd up` call sites) now REFUSES a non-loopback bind
#            while the flag is not explicitly off (0/false/no/off): exit
#            1 with the remedy (the real WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN
#            pair per docs/DEPLOYMENT.md §12.11 AND the flag off), BEFORE
#            the daemon probe, before .docker.env is minted, before any
#            container starts. Loopback binds and an unset bind (the
#            default) are untouched; no compose contract, env knob name,
#            port or default changes. Pinned by
#            tests/security/test_docker_published_api_webauthn_p337.py —
#            the source pins + the real-script bash rows under a
#            recording docker fake.)
# Version : 2.53.0 (2026-12-30 — P335, the P334 follow-through, a
#            NO-RUNG wave [v1.2.108 holds; the census HOLDS 48/158]):
#            `seed` STOPS ON SIGTERM. The temp-log trap was
#            `EXIT INT TERM` — bash runs an EXIT trap on a fatal
#            signal too, and listing INT/TERM WITHOUT an `exit`
#            replaces the default terminate action, so a SIGTERM
#            addressed to a running seed (a CI timeout, `kill`) was
#            swallowed and the bootstrap ran on (measured: exit 0
#            after the child finished). The trap is now `EXIT`
#            alone: the log is still removed on both outcomes and a
#            Ctrl-C still stops the seed. No command, knob, compose
#            contract or default changes.)
# Version : 2.52.0 (2026-12-30 — the contained-stack Docker refresh, a
#            NO-RUNG wave [v1.2.108 holds; the census HOLDS 48/158]: the
#            owner's two-part request — the contained stack as a ONE-
#            COMMAND backend environment for agents and humans, driven
#            over HTTP with or without apps/web. (1) `seed` streams the
#            api container's log into E2E_BACKEND_LOG for the substrate
#            bootstrap (the P197 verification-token channel: the token
#            rides api stdout — `docker logs`, never the host's
#            /tmp/backend.log — so the pre-refresh `seed`/`onboard` died
#            with "no verification token" on every fresh host). (2) `test`
#            mounts the repo root READ-ONLY at /repo and runs the suite
#            from /repo/apps/backend (92 test files resolve the repo root
#            as Path(__file__).parents[4] — from /app alone they died at
#            collection; the z-sandbox mirror's live-proven shape) with
#            git + ripgrep in the throw-away layer and RUFF_CACHE_DIR off
#            the read-only mount. (3) `up`/`reinit` print the next useful
#            commands (health URL, seed, smoke, test, db/query, logs) and
#            run the health sweep once, so a STALE volume is flagged at
#            boot with the exact remedy (python3 scripts/apply_p332_rung.py
#            host-side, or reinit). (4) `health` prints the remedy footer
#            on an UNHEALTHY verdict; the health check's census moves to
#            the framework-excluding pg_class form (the pre-refresh
#            information_schema count inflated to 50 after `test` ran
#            against test_ledgersg_dev — a false UNHEALTHY). The compose
#            contract, every env knob name and every default are
#            UNCHANGED; the P332 populated-database guard is untouched —
#            initdb loads FRESH databases only and a populated database
#            still refuses a bare reload.)
# Version : 2.51.0 (P332 — the posture rung, a RUNG wave [v1.2.107 ->
#            v1.2.108; the census HOLDS 48/158 — a constraint-validation
#            move and an ACL move are census-blind]: the 2026-12-29 audit
#            report 4's S-1 + S-5 — core.organisation.chk_igds_evidence
#            (shipped NOT VALID by the P221 grandfathering) is VALIDATED
#            and the dead table-level INSERT grant of ledgersg_app on
#            audit.event_log is REVOKED (both writers are SECURITY
#            DEFINER; the append-only guarantee no longer leans on RLS
#            policy state). The same revision lands the P332 populated-
#            database GUARD at the schema file's head (r4's S-4): a load
#            over a database that already carries the LedgerSG schemas
#            REFUSES unless -v ledgersg_force_reload=1 — the initdb chain
#            loads FRESH databases and is unaffected. A STALE pre-v1.2.108
#            volume keeps the NOT VALID constraint + the dead grant, so
#            tests/check_docker_health.py gains the P332_IGDS_VALIDATED +
#            P332_AUDIT_INSERT_REVOKED probes and docker-initdb/02-test-db.sh
#            carries the same verify_p332_rung_or_die first-boot mirror +
#            refusal posture [remedy: reinit or re-run
#            scripts/apply_p332_rung.py host-side]). The orchestrator's own
#            contract otherwise UNCHANGED — no new env knob, no port
#            change; the health sweep picks up the new probes automatically).
# Version : 2.50.0 (P331 — the audit auth-shape vocabulary rung, a
#            RUNG wave [v1.2.106 -> v1.2.107; the census HOLDS 48/158 —
#            a function-body move is census-blind, the p274 precedent]:
#            the 2026-12-29 audit report 4's L-06 — audit.append_event's
#            own core.app_user whitelist lagged the chk_event_log_action
#            CHECK vocabulary, so the MFA consume path's RECOVERY_CODE_USED
#            emission was refused 42501 and dropped on the fail-open leg
#            [a burned recovery code left no evidence]. The schema file's
#            re-created function rides the compose contract UNCHANGED (a
#            fresh boot carries the word at initdb); a STALE pre-v1.2.107
#            volume silently drops the emission, so
#            tests/check_docker_health.py gains the P331_AUDIT_WORD probe
#            [a fresh boot must carry the word in audit.append_event in
#            both databases] and docker-initdb/02-test-db.sh carries the
#            same verify_p331_rung_or_die first-boot mirror + refusal
#            posture [remedy: reinit or re-run scripts/apply_p331_rung.py
#            host-side]). The orchestrator's own contract otherwise
#            UNCHANGED — no new env knob, no port change; the health sweep
#            picks up the new probe automatically).
# Version : 2.49.0 (P326 — the container-lane v1.2.106 parity mirror, a
#            RUNG-lane wave [no schema change this wave — the P325 rung
#            already landed on the bare-metal lane; this is its container
#            mirror]: the P325/L-4 statutory-retention closure's own
#            container half — tests/check_docker_health.py gains the
#            P325_RESTRICT probe [a fresh boot must carry the five
#            statutory-evidence org FKs — core.consent_record,
#            core.pdpa_breach_log, core.filing_break_glass,
#            core.uen_claim, gst.reminder_delivery — as ON DELETE
#            RESTRICT in both databases; a stale pre-v1.2.106 volume
#            silently carries the CASCADE org FKs the ORM PROTECT
#            mirrors fight at runtime] and docker-initdb/02-test-db.sh
#            carries the same verify_p325_rung_or_die first-boot mirror
#            + refusal posture). The compose contract UNCHANGED — both
#            databases take the rung at initdb from the schema file
#            itself. The orchestrator's own contract otherwise UNCHANGED
#            — no new env knob, no port change; the health sweep picks
#            up the new probe automatically).
# Version : 2.48.0 (P324 — the filing-evidence integrity, a RUNG wave
#            [v1.2.104 -> v1.2.105; the census holds 48/158 — column-only,
#            census-blind]: the 2026-12-28 audit report 5's N-2 — the schema
#            rung v1.2.105 rides the compose contract UNCHANGED (the two
#            evidence columns gst."return".computed_boxes_snapshot +
#            review_evidence are JSONB ADD COLUMN IF NOT EXISTS at initdb;
#            a STALE volume refuses the compute's immutable snapshot write
#            with an undefined-column error, so tests/check_docker_health.py
#            gains the P324_EVIDENCE_COLUMNS probe [a fresh boot must carry
#            both columns in both databases] and docker-initdb/02-test-db.sh
#            carries the same first-boot mirror + refusal posture). The
#            contained test lane (stack_test) rides the P307 seam exports
#            verbatim. The orchestrator's own contract otherwise UNCHANGED —
#            no new env knob, no port change; the health sweep picks up the
#            new probe automatically).
# Version : 2.47.0 (P310 — the apportionment's own provenance, a RUNG
#            wave [v1.2.101 -> v1.2.102; the census holds 48/158 — a
#            CHECK move is census-blind, the p294/p295 precedent]):
#            the five 2026-12-26 audit reports' repo-side convergence —
#            THE CONTAINER LANE: the schema rung v1.2.102 rides the
#            compose contract unchanged (the schema volume mount
#            carries the GST_APPORTIONMENT source_type value natively;
#            a STALE volume refuses the filing seam's statutory
#            apportionment entry INSERT with a CHECK violation, so
#            tests/check_docker_health.py gains the P310_SOURCE_TYPE
#            probe [a fresh boot must carry the value] and
#            docker-initdb/02-test-db.sh carries the same first-boot
#            mirror + refusal posture; both dev databases take the
#            rung at initdb time). The contained test lane (stack_test)
#            rides the P307 seam exports verbatim — the rung apply
#            scripts and the p244-family machinery dial db through
#            TEST_PG_HOST/PGHOST from inside the throw-away layer.
#            The orchestrator's own contract otherwise UNCHANGED — no
#            new env knob, no port change; the health sweep picks up
#            the new probe through tests/check_docker_health.py's own
#            pin family.
# Version : 2.46.0 (P306 — the writer's own doctrine + the era's own
#            mirror's own arithmetic, a NO-RUNG wave [v1.2.101 holds;
#            the census holds 48/158]: the P304 changeset self-audit's
#            validated set + the owner's post-P304 landing (session_
#            615 + the register's wave-5 section 15 + the z-mirror
#            rebuild log — the mirror validated P304 end-to-end at
#            5142/1394, the re-aim row closed on the feedback) —
#            THE CODE SIDE: the E111 capture-side completion (the
#            header regex now sees the FULL dotted-digit run, so a
#            4-part hand-edit '1.2.101.1' reaches the guard whole
#            instead of truncating to the equated '1.2.101' prefix —
#            the false silent reproduced live on the check function
#            before the fix; +1 pin t8 RED-first + the t6/t7
#            hardening: the arm's id/level assertions + the Nd
#            value-naming); the doc side (the committed mirror
#            rebuild log's 27 published dev-default values redacted
#            per the P301 marker pattern — the CON-C3 archive-tier
#            doctrine; the manifest's byte format restored; the
#            Hostinger arithmetic row's range label re-aimed);
#            backend 5142 -> 5143, web 1394 and e2e 86 hold, badge
#            6622 -> 6623.
#            The compose contract UNCHANGED — no schema rung, no new
#            env knob, no port or health change; the census pin
#            (48/158) and the health probe family hold verbatim.)
# Version : 2.41.0 (P301 — the mirror's arithmetic made honest, a
#            NO-RUNG wave [v1.2.101 holds; the census holds 48/158]:
#            the P300 changeset self-audit's validated set + the
#            owner's 2026-12-25 z-mirror rebuild round's repo-side
#            residue — the p178 count-parity closure (the owner's
#            round had reverted the runner's backend expect-lines to
#            the P299-tree count off the HEAD manifest; the lines
#            re-aimed at the manifest, the owner's unprivileged
#            pytest leg + image-side bakes untouched), the E111
#            parse guard's doctrine alignment (the ledger-side
#            isdigit was looser than the stamper's own isascii
#            doctrine — a superscript row crashed the check registry
#            outside the never-crash clause and an Arabic-Indic row
#            parsed numeric-equal masking drift; both shapes now
#            malformed, skipped boot-safely), the archive tier's
#            second residue (5 eyJ placeholders across 2 more
#            docs/archive/ files redacted — the docs/archive eyJ
#            sweep answers ZERO for real), and the b3 re-anchor's prose
#            honesty (the pre-P298 walk named calendar-anchored, the
#            12-of-12 claims scoped to their two verified
#            invariants; comment-only, behavior byte-identical).
#            The compose contract UNCHANGED — no schema rung, no new
#            env knob, no port or health change; the census pin
#            (48/158) and the health probe family hold verbatim.)
# Version : 2.40.0 was P300 — the boot gate's own arithmetic, a
#            NO-RUNG wave [v1.2.101 holds; the census holds 48/158]:
#            the P299 changeset self-audit's validated set — the
#            E111 rung-drift boot check's LEXICAL-MAX repair (the
#            numeric-tuple doctrine, the stamper's own shape: a
#            fully-runged volume holding BOTH 1.2.99 and 1.2.101
#            rows answered '1.2.99' lexically and the check
#            false-fired "the ledger trails the file" on every
#            volume that had received all rungs since v1.2.100 —
#            the P294 a2-probe fix's own missed family member;
#            the a6 boot pin's vacuous endswith filter re-aimed at
#            the real check id with the drifted arm it never had),
#            the CON-C3 archive-tier redaction (the landed update
#            report's expansion — 9 committed JWT literals across
#            3 docs/archive/ files redacted at HEAD; revocation +
#            history scrub stay owner-side), the b3 clock re-anchor
#            (the pin's 4-of-12 discrimination widened to 12-of-12
#            + the non-vacuity guard), and the parity gate's
#            doc-truth tail (the drift-vs-leaked-scratch exit
#            precedence documented; the refusal prints join stderr).
#            The compose contract UNCHANGED — no schema rung, no new
#            env knob, no port or health change; the census pin
#            (48/158) and the health probe family hold verbatim.)
# Version : 2.39.0 was P299 — the prescribed grid's own disclosure, a
#            NO-RUNG wave [v1.2.101 holds; the census holds 48/158]:
#            the P298 changeset self-audit's validated set — the
#            quarterly missing-periods disclosure RE-FIX (the cycle
#            now anchors on the org's own prescribed grid:
#            gst_prescribed_offset_months, the P111 IRAS-assigned
#            offset — NULL = the calendar grid; the first anchor
#            at-or-after the registration month; the monthly P158
#            forward anchor — the disclosure's grid now equals the
#            create path's own grid), the schema-parity gate's exit
#            contract (the typed psql refusal, the infra/drift exit
#            split, the PGUSER identifier validation, the loud
#            scratch-drop failure, the auth_ test-runner residue
#            scoped out of the census + the table-scoped dimensions),
#            and the pin re-aims (the banking guard at the BEHAVIOR;
#            the b2 grid pin; the query-count N-independence pin). The
#            dependency-security triage (the web tree's es-toolkit/
#            parse5 lockfile bumps — the backend stack untouched),
#            the rung-tooling era honesty (apply_p243's census
#            allow-list admits the current 48/158 pair; the 11
#            pre-P244 scripts resolve psql portably; p288/p294
#            delegate to the shared _rung_pre_flight gate), the
#            operational-doc secret redactions (the Docker Hub PAT +
#            the committed refresh JWT — the compose/stack contract
#            itself unchanged), the fail-closed restore runbook, and
#            the NEW make schema-parity gate (the fresh-load-vs-live
#            11-dimension catalog diff). The compose contract
#            UNCHANGED — no schema rung, no new env knob, no port or
#            health change; the census pin (48/158) and the health
#            probe family hold verbatim.)
#            2.37.0 was P286 — the ratchet's own teeth: the registered
#            rung family lands as schema v1.2.98 — the six auth-table
#            DELETE REVOKEs (totp_device, totp_recovery_code,
#            webauthn_credential, webauthn_challenge,
#            password_reset_token, email_verification_token — the
#            least-privilege answer, no code path deletes them), the
#            one-default partial unique index
#            uq_user_organisation_one_default (the P285/C3 demotion
#            made structural), journal.entry's org FK CASCADE →
#            RESTRICT (the immutable GL never reads as
#            org-delete-cascadable); the coverage POST boundaries ride
#            strict serializers (unknown keys + non-scalars refuse
#            typed); the dashboard gains the unfiled GST liability
#            line; the replay revocation survives an audit-writer
#            outage. The compose contract UNCHANGED — the schema rides
#            the initdb mount + apply_p286_rung.py on held volumes;
#            the census HOLDS 48/158.)
#            2.36.0 was P285 — the six-report convergence wave, the
#            evidence's own honesty: the Peppol settings GET returns
#            the non-secret AP pair (the reload-then-unrelated-save
#            round-trip no longer wipes the stored AP credentials);
#            the coverage totals count LATE_SUBMITTED/TIMING_UNKNOWN
#            inside `submitted` with the additive late_submitted +
#            timing_unknown disclosure counters; _component_amounts
#            skips BCRS deposit lines (the F5 engine's own GST-exempt
#            pass-through exclusion); supersede_declaration reads the
#            original under select_for_update (the concurrent
#            double-POST becomes the typed refusal) with a CRITICAL
#            audit row; a replayed refresh token revokes the whole sid
#            lineage; org-scoped mutations on a deactivated org refuse
#            the typed organisation_inactive; the retention archive
#            carries every statutory field (archive_version 2); the
#            schema rung v1.2.97 — the coverage DELETE policy (the
#            rebuild sweep becomes real under FORCE RLS; manual rows
#            stay append-only) + the ledgersg_retention role gate
#            alongside the app.retention_purge GUC. The compose
#            contract UNCHANGED — the schema rides the initdb mount +
#            apply_p285_rung.py on held volumes; the health gate +
#            the census pin (48/158) updated in-step).
#            2.35.0 was P275 — the two-way model's BUILD side (the
#            honesty, the write seam's affordance close: the coverage
#            position read's return block gains the ADDITIVE `status`
#            member — the return's own lifecycle status, the
#            filed-period pre-disclosure (the web declaration form
#            gates on the immutable family FILED/AMENDED/EXPIRED the
#            POST refuses with coverage_period_filed before the
#            operator types); the web CoverageDialog's declaration
#            form gains the POST's own full vocabulary — the
#            direction/document-type/supply-type selects, the
#            exclusion reason required when OUT_OF_SCOPE, the GST
#            input disabled for non-standard supplies (the payload
#            sends 0), the period-bounded date input (min/max from
#            the position's own return block), and the counterparty
#            honest fallback (empty sends null — "Unknown
#            counterparty"); the POST's own contract UNCHANGED —
#            every refusal family stands exactly as before; a
#            read-key/web-side change, the compose contract
#            UNCHANGED).
#            2.32.0 was P272 — the coverage declaration write seam's
#            evidence honesty: a JSON null in any of the declaration
#            POST's five optional string fields (document_ref,
#            counterparty_name, counterparty_uen, evidence_ref,
#            exclusion_reason) now takes the ABSENT key's semantics —
#            the pre-P272 str(None) coercion stored the literal
#            string "None", fabricating statutory evidence (an
#            evidence_ref: null row read SUBMITTED), fabricating an
#            exclusion (exclusion_reason: null read EXCLUDED and
#            bypassed the OUT_OF_SCOPE reason requirement), and keying
#            rows on the ref "None"; the web CoverageDialog's form
#            retires the synthetic DECLARED-{ref} evidence string and
#            gains the operator's own document-date input + the
#            optional IRAS submission-reference input; a
#            write-validation/UI-side change, the compose contract
#            UNCHANGED).
#            2.31.0 was P271 — the coverage totals' status-vocabulary
#            honesty: the coverage GET's totals object gains the
#            additive `declared` key — the count of rows whose
#            submitted_at is set but whose evidence_ref is null (the
#            P263 operator-assertion doctrine: a declaration of
#            intent, never a statutory submission; pre-P271 such a
#            row fell into NO bucket and the totals read an
#            all-zero dict over a covered document); the five
#            disjoint buckets now count every row exactly once,
#            never_submitted keeps the never-ATTEMPTED doctrine; a
#            read-side change, the compose contract UNCHANGED).
#            2.30.0 was P270 — the coverage reads' content honesty: the
#            GET gains the NEW additive stale_source_rows key — the
#            count of source-linked ledger rows whose materialised
#            content no longer matches what the build would
#            materialise from the source document's current content
#            (the amounts, the document date, the return's filing-due
#            basis, the document type — the drift that previously
#            read a clean all-clear over stale rows; manual
#            declarations are never stale by design, the
#            attempt-dependent channel/evidence fields are never
#            compared) + the activation.ledger_stale flag's
#            either-of-three basis (missing OR extra OR stale); a
#            read-side change, the compose contract UNCHANGED).
#            2.29.0 was P269 — the coverage missing read's identity
#            alignment: the GET's missing_source_rows membership moves
#            from the bare ref to the ledger row's OWN identity triple
#            (the direction/ledger_type/ref of
#            uq_invoicenow_coverage_document; the DB enforces
#            source-document uniqueness only per org+type+number, so
#            two documents of different types legitimately share a
#            number — the pre-P269 read let one identity's row
#            satisfy another's: the cross-type and cross-direction
#            FALSE-CLEAN arms) + the AGENTS.md Total Passing row's
#            drift closure (the p159 gate's new total pin) + the
#            registered-models baseline (the plan's §1 table maps the
#            next wave's intake); the compose contract UNCHANGED.
#            2.28.0 was P268 — the coverage staleness read: the GET's
#            missing_source_rows membership moves to the build's own
#            tax-point basis (the N-08 read-side twin) + the NEW
#            additive extra_source_rows key (M03's over-complete
#            side, the ledger_stale flag on either side; a read-side
#            change, the compose contract UNCHANGED).
#            2.27.0 was P267 — the filing-seam window: the F7 filing path
#            gains the five-year correction-window gate (the same
#            _f7_correction_window_close calendar-anniversary rule the
#            amend/request seams carry — the audits' GST-04 "check
#            both limits at submission"; a typed refusal, the compose
#            contract UNCHANGED); the corpus-claim honesty gate joins
#            the suite's posture (the p233 family's g6 row).
#            2.26.0 was P266 — the test-hygiene closure: the boot family
#            gains ledgersg.E112 (the object-set census gate — the
#            container health's five-service sweep is unchanged; the
#            new check rides the SAME manage.py check call); the
#            warnings-ratchet operator gate joins the suite's posture
#            (make warnings-ratchet); the compose contract UNCHANGED).
#            2.25.0 was P265 — the standing-register closure: the
#            steady-state probe's apply-path stamp row re-aims at
#            v1.2.89 (the linkage re-pointing guard rung —
#            tests/check_docker_health.py's P263_APPLY_PATH_STAMP_SQL
#            + its P265-armed label); the compose contract UNCHANGED.
#            2.24.0 was P263 — the audits' migration-provenance family:
#            the initdb chain ARMS the apply-path stamp at first boot
#            (docker-initdb/02-test-db.sh) + the steady-state probe
#            gains the P263-armed apply-path stamp row; the compose
#            contract UNCHANGED.
#            2.23.0 was P262 — the per-org isolation: the reminder
#            sweep's raise dropped; the check contract UNCHANGED.
#            2.22.0 was P261 — the class-map closure: the immune-family
#            claims promoted to an oracle; 2.21.0 was P260 — the family-wide
#            guard adoption: the guard wired into every marker-pair
#            extractor + three spans re-fenced; 2.20.0 was
#            P259 — the p243 insertion fix: the extraction fence +
#            the shared _extraction_guard + the live census pair;
#            the settlement
#            evidence columns become org-scoped composites (the pair
#            HOLDS 48/157) + the migration-runner assurance family
#            (the append_event replacement + the ordered-history
#            stamp gate); the check contract UNCHANGED. The mirror
#            refresh must apply the composite-FK rung before the
#            re-stamp). 2.18.0 was P257 — NO schema rung;
#            rung; the check contract UNCHANGED (the pair holds
#            48/157); the wave's fixes are service-copy — the coverage
#            deadline's statutory pair, the F7 calendar anniversary,
#            the race fallback's fingerprint, the supply-type
#            quartet). Docker unavailable in the authoring sandbox
#            again this session; the z-mirror refresh stays
#            REGISTERED). 2.17.0 was P256 — the v1.2.86/v1.2.87
#            rung witnesses: the session_revoke table + its
#            rls_select_session_revoke policy (the refresh-path RLS
#            fence's read target — the 2026-12-19 audits' H02) and the
#            totp_device.last_used_counter column (the P253
#            future-window pin) — asserted on BOTH databases so a
#            stale volume predating v1.2.86 surfaces UNHEALTHY;
#            Docker unavailable in the authoring sandbox this session,
#            the z-mirror refresh stays REGISTERED). 2.16.0 was P236 — the journal-invariant backstop rung joins
#            the health contract: check_docker_health.py gains the
#            v1.2.77 probes [validate_balance's base-vs-transaction
#            arm + the per-currency transaction arm, the
#            enforce_period_date_window period backstop, the
#            force_posting_txid INSERT force — asserted on BOTH
#            databases; the self-test's own stale-volume leg]; the
#            initdb chain's 02-test-db.sh mirrors the three probes at
#            first boot; a stale volume surfaces UNHEALTHY naming
#            scripts/apply_p236_rung.py. 2.15.0 was P230 — the mount-truth landing: the compose
#            scripts mounts repaired to ../../scripts [the pre-P230
#            ../scripts resolved to the NONEXISTENT apps/scripts — the
#            api/beat containers crash-looped on the missing
#            seed_beat_tasks.py; the P229 plan claimed this fix but it
#            never landed]; the shell dispatch forwards its args
#            [shell -c 'pwd' actually ran nothing before — the
#            with-args branch was dead code]; stack_test honours
#            POSTGRES_TEST_DB; the P229 rung probes [the
#            access_revoked_before column + the exhaustive reference
#            grant census] join the health contract. P227 — the lineage-seal body probe joins the
#            health check + the initdb chain; P223 — the audit-writer truth pair joins the
#           health contract: check_docker_health.py now probes BOTH the
#           merged-audit-vocabulary class [the P221/P222 missing-comma
#           concatenation — a merged CHECK literal keeps every COUNT
#           green while silently refusing every IGDS/MFA emit; the
#           word-list census answers 0 merged words on both
#           databases] AND the append_event organisation-branch
#           existence check [the LSG8-M09 drift: a BOGUS
#           core.organisation UUID must RAISE at the writer — a
#           stale volume still carrying the P221 bare assignment
#           silently lands the bogus row and now surfaces
#           UNHEALTHY]. Both probes validated against the live
#           v1.2.67 stack this session; the version probe's drift
#           report names the class on a stale volume. 2.11.0 was P179 —
#           the PG 17 family alignment: the db image
#           joins the dev sandbox and the docker/ z-sandbox mirror at
#           postgres:17-trixie [the same live-verified manifest digest],
#           retiring the musl alpine base for the glibc trixie one so
#           the collation behaviour matches all three environments;
#           the db healthcheck's first-boot start_period moves to the
#           mirror's own proven 180s budget. The `update` entry now
#           warns the PG-major note: a pre-P179 postgres_data volume
#           must reinit or dump/restore — the 17 binaries refuse the
#           16 data directory). 2.10.0 was the P154 agent-reset (the
#           `reset` subcommand executes the canonical compactor INSIDE
#           the api container [docker exec → /repo-scripts/
#           compact_demo_substrate.py — the post-experiment restore of
#           the demo book to the canonical 12-document substrate; the
#           compose mounts the repo-root scripts/ read-only at
#           /repo-scripts]. 2.9.0 was the P145 agent-onboarding
#           completion (the `onboard` subcommand + the worker pair's
#           healthchecks). 2.8.0 was the P128 colour-code repair (all
#           six log colours restored verbatim).
#           P119 was the cloud-ergonomics batch: the API/DB
#           container-name constants DEFINED [the shell/version entries
#           referenced them undefined — an "unbound variable" death
#           under set -u on every daemon host], the DB + Redis bind
#           knobs joining the P106 API pair [LEDGERSG_DOCKER_DB_BIND /
#           LEDGERSG_DOCKER_REDIS_BIND — a cloud host deliberately
#           publishes the backend services for off-host agents,
#           loopback-only by default], and the health check's --json
#           output [machine-readable, the AI-agent contract]. P110 was
#           the agent-ergonomics completion [the TTY-agnostic exec
#           seam, `query`, `update`, the version probe's drift
#           extensions]; P106 the cloud pair [LEDGERSG_DOCKER_API_BIND
#           + LEDGERSG_API_URL]; P95 the .docker.env secrets generator
#           + the least-privilege app role; P98 the agent-ergonomics
#           pair [seed + manage]; P104 reinit + the verification pair
#           [test + shell]. The non-Docker serving path remains
#           docs/DEPLOYMENT.md §12.1 systemd/gunicorn.)
#           P336/F5 (the backend Docker family — deliberately NO
#           version entry: the version cells are owned elsewhere in
#           this wave): the serving trio (api/celery/beat) runs the
#           SERVICE profile (config.settings.service — the Docker/
#           script API entrypoint profile; the compose anchor named
#           the development profile before, which pins DEBUG on and
#           signs every JWT with a repo-public throwaway key whatever
#           the compose's DEBUG/SECRET_KEY knobs said). `up`/`reinit`/
#           `update` now report a failed `up --wait` with the commands
#           that explain it (the service profile REFUSES a weak
#           SECRET_KEY at boot); `up` prints the profile and the boot
#           order; `health` adds the checker's own authenticated Redis
#           PING and the explicit test-database existence probe. No
#           command, env knob, port or compose service changes.)
# Last Updated: 2026-12-31
# ============================================================================

set -euo pipefail  # Exit on error, undefined variables, and pipe failures

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_NAME="$(basename "$0")"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose.yml"
HEALTH_CHECK="$SCRIPT_DIR/tests/check_docker_health.py"
# P119: the container names the exec paths address. The shell/version
# entries referenced these UNDEFINED before this sprint — an "unbound
# variable" death under set -euo pipefail on every daemon-equipped host
# (bash -n cannot see the class; the standing gate
# tests/security/test_docker_cloud_ergonomics_p119.py now pins both the
# definitions and the undefined-reference census).
API_CONTAINER="ledgersg_api"
DB_CONTAINER="ledgersg_db"
# P106: the API base URL is ENV-DRIVEN (LEDGERSG_API_URL, default the
# compose-published loopback port) — `seed`/`smoke`/`health` drive the
# PUBLISHED endpoint, so a cloud host (LEDGERSG_DOCKER_API_BIND=0.0.0.0)
# or an off-host operator drives the stack without editing this file.
API_BASE="${LEDGERSG_API_URL:-http://127.0.0.1:8000}"
API_URL="${API_BASE}/api/v1/health/"
SMOKE_LOGIN_URL="${API_BASE}/api/v1/auth/login/"
# P94: the smoke credentials are ENV-OVERRIDABLE with the canonical demo
# defaults (the bootstrap substrate; see scripts/bootstrap_demo_substrate.py)
# — a container stack seeded with different credentials needs no script
# edit. The smoke test is decisive: a 401 here means the substrate is
# not seeded (or the override is wrong).
SMOKE_EMAIL="${SMOKE_EMAIL:-demo@ledgersg.sg}"
SMOKE_PASSWORD="${SMOKE_PASSWORD:-demo1234pass}"
SMOKE_LOGIN_BODY="$(printf '{"email":"%s","password":"%s"}' "$SMOKE_EMAIL" "$SMOKE_PASSWORD")"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m'

log_info()    { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error()   { echo -e "${RED}[ERROR]${NC} $1"; }
log_header()  { echo -e "${PURPLE}============================================${NC}"; echo -e "${PURPLE}$1${NC}"; echo -e "${PURPLE}============================================${NC}"; }

# ============================================================================
# P93 EXIT CONTRACT: 0 ok · 1 failed · 2 skipped (no docker daemon)
# The same contract tests/check_docker_health.py carries — a daemonless
# environment is NOT a failure, but it is also not a pass.
# ============================================================================

# P110: TTY-AGNOSTIC EXEC. The pre-P110 `db`/`manage`/`shell` entries
# passed `docker exec -it` unconditionally — a non-interactive caller
# (an AI agent piping commands, a CI lane, `curl | bash`) gets "the
# input device is not a TTY" and NONE of the three entries work. The
# documented contract ("a fully contained environment that AI agents
# can interact with") demands the piped path work: -it only when a
# TTY exists on BOTH stdin and stdout, plain exec otherwise.
if [ -t 0 ] && [ -t 1 ]; then
    DOCKER_TTY="-it"
else
    DOCKER_TTY=""
fi

require_daemon() {
    if ! docker info >/dev/null 2>&1; then
        log_warning "SKIP — no docker daemon available; the contained stack cannot be managed here"
        exit 2
    fi
    if ! docker compose version >/dev/null 2>&1; then
        log_error "docker compose (v2 plugin) is required — install docker-compose-plugin"
        exit 1
    fi
}

# P337 (the contained stack's WebAuthn posture; hardening): the compose
# anchor defaults WEBAUTHN_CONTAINED_LOOPBACK to 1 — the loopback-
# contained posture (the dev RP pair is this stack's truthful posture
# while NO browser calls it). LEDGERSG_DOCKER_API_BIND=0.0.0.0 publishes
# the api beyond the loopback, and a browser reaching a loopback-posture
# api would register and verify passkeys against the dev RP ID/origin —
# the exact refusal the flag waves through, now on a served surface. The
# boot path (up / onboard / reinit / update — the `compose_cmd up` call
# sites) REFUSES the combination BEFORE anything starts: before the
# daemon probe (a daemonless host gets the refusal, not the SKIP), before
# .docker.env is minted, and before `update` pulls. A published api needs
# the real WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN pair (docs/DEPLOYMENT.md
# §12.11) through a compose override file AND the flag explicitly off.
# Loopback binds (127.0.0.1 / localhost / ::1 — the bracketed IPv6 form
# included) and an unset/blank bind (the compose default 127.0.0.1) are
# the loopback-only stack and need none of this. Exit 1 (the contract's
# "failed"), the same code as every other validation refusal here.
is_loopback_bind() {
    local value="${1:-}"
    value="$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
    if [[ -z "$value" ]]; then
        return 0
    fi
    case "$value" in
        127.0.0.1|localhost|::1|\[::1\]) return 0 ;;
        *) return 1 ;;
    esac
}

webauthn_contained_loopback_off() {
    # True ONLY when the flag is EXPLICITLY falsy: 0 / false / no / off
    # (case-insensitive, surrounding whitespace ignored). Unset or blank
    # is the compose default (1, the loopback posture); 1/true/yes/on and
    # any other value keep it on — none of them is the explicit opt-out.
    local value="${LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK:-}"
    value="$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
    case "$value" in
        0|false|no|off) return 0 ;;
        *) return 1 ;;
    esac
}

refuse_published_api_on_loopback_passkeys() {
    if is_loopback_bind "${LEDGERSG_DOCKER_API_BIND:-}"; then
        return 0
    fi
    if webauthn_contained_loopback_off; then
        return 0
    fi
    log_error "refusing to start: LEDGERSG_DOCKER_API_BIND=${LEDGERSG_DOCKER_API_BIND} publishes the api beyond the loopback,"
    log_error "                 but the stack keeps the loopback-contained passkey posture (WEBAUTHN_CONTAINED_LOOPBACK defaults on)"
    log_error "  a published api needs the real WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN pair (docs/DEPLOYMENT.md §12.11) through a compose"
    log_error "  override file AND the flag off: export LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK=0 (0/false/no/off)"
    log_error "  nothing was started. The loopback-only stack (the default) needs none of this: unset LEDGERSG_DOCKER_API_BIND"
    exit 1
}

# P95/A05: the compose carries NO credential literal — every secret is
# env-sourced and REQUIRED (${VAR:?…}); `up`/`reinit` mint them into a
# git-ignored .docker.env next to the compose file (docker compose also
# reads it implicitly, but the explicit flag keeps the source visible).
DOCKER_ENV_FILE="$SCRIPT_DIR/.docker.env"

ensure_docker_env() {
    if [ ! -f "$DOCKER_ENV_FILE" ]; then
        log_info "generating $DOCKER_ENV_FILE (the git-ignored secret file)"
        {
            echo "# LedgerSG contained-backend-stack secrets (P95)."
            echo "# Generated by $SCRIPT_NAME $(date -u +%Y-%m-%dT%H:%M:%SZ); git-ignored — regenerate with reinit if lost."
            echo "LEDGERSG_DOCKER_SECRET_KEY=$(head -c 64 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
            echo "LEDGERSG_DOCKER_DB_PASSWORD=$(head -c 24 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
            echo "REDIS_PASSWORD=$(head -c 24 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
            # P122/M-05 (audit 1): the app password is minted RANDOM —
            # the same recipe as the other secrets. The published
            # placeholder never lands in a fresh stack; the E096 boot
            # guard would refuse to serve it. Override in the file for
            # a seeded substrate (the dev parity password).
            echo "LEDGERSG_DOCKER_APP_PASSWORD=$(head -c 24 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
            # P351 (the contained-stack MFA enrolment closure): the two
            # MFA keys the service profile needs — the Fernet envelope
            # key (begin_enrollment's seal fails closed without it) and
            # the recovery pepper (the P350 serving-posture mint gate
            # refuses an un-peppered confirm). No pre-P351 stack can
            # hold sealed rows (the seal itself was impossible), so the
            # mint never orphans anything.
            echo "LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY=$(head -c 32 /dev/urandom | base64 | tr -d '\n' | tr '+/' '-_')"
            echo "LEDGERSG_DOCKER_MFA_RECOVERY_PEPPER=$(head -c 48 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
        } > "$DOCKER_ENV_FILE"
        chmod 600 "$DOCKER_ENV_FILE"
        log_success "secrets minted (random app password — read it from $DOCKER_ENV_FILE for direct psql as ledgersg_app)"
    fi
}

# P351: the idempotent MFA append — a pre-P351 .docker.env (minted
# before the two MFA rows existed) gains them on the next orchestrator
# run WITHOUT reinit (which would destroy the volumes). Safe by
# construction: no pre-P351 stack can hold sealed TOTP rows (the seal
# itself failed closed), so a fresh envelope key never orphans anything.
ensure_mfa_env_rows() {
    if [ -f "$DOCKER_ENV_FILE" ] && ! grep -q "^LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY=" "$DOCKER_ENV_FILE"; then
        log_info "appending the P351 MFA rows to $DOCKER_ENV_FILE (the contained stack's enrolment keys)"
        {
            echo "# P351 (the MFA enrolment closure): appended — this file predates the two rows."
            echo "LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY=$(head -c 32 /dev/urandom | base64 | tr -d '\n' | tr '+/' '-_')"
            echo "LEDGERSG_DOCKER_MFA_RECOVERY_PEPPER=$(head -c 48 /dev/urandom | base64 | tr -d '\n' | tr -d '=+/')"
        } >> "$DOCKER_ENV_FILE"
        chmod 600 "$DOCKER_ENV_FILE"
        log_success "MFA rows appended (the enrolment keys are now in $DOCKER_ENV_FILE)"
    fi
}

compose_cmd() {
    ensure_docker_env
    ensure_mfa_env_rows
    # P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01): the build-provenance
    # knob, refreshed on EVERY compose invocation — the checkout's HEAD
    # SHA unless the operator overrides it. Deliberately NOT minted
    # into .docker.env (a persisted SHA would go stale after a git pull
    # and a STALE provenance claim is worse than none); the compose
    # build anchor forwards it into the Dockerfile's ARG, the image
    # bakes it, and /api/v1/health/ self-reports it as build_sha.
    # Fail-soft outside a git tree (the empty default — no build_sha).
    export LEDGERSG_DOCKER_BUILD_SHA="${LEDGERSG_DOCKER_BUILD_SHA:-$(git -C "${SCRIPT_DIR}/../.." rev-parse HEAD 2>/dev/null || echo "")}"
    docker compose -f "$COMPOSE_FILE" --env-file "$DOCKER_ENV_FILE" "$@"
}

# P336/F5: the shared explanation for a failed `up --wait` (the three
# call sites — up/reinit/update — keep their own explicit
# `compose_cmd up -d --wait`: the P94 gate reads the wait IN each
# function, and the wait is the contract). Under set -e the failure was
# a bare compose non-zero exit; these lines name the commands that
# explain every failure class. The service profile REFUSES a weak
# SECRET_KEY at boot (the api then crash-loops and --wait times out) —
# a refusal the pre-P336 development profile could never make, so the
# operator gets the remedy here. Logging only; the caller exits 1.
explain_up_wait_failure() {
    log_error "compose up --wait FAILED — a service did not reach healthy"
    log_error "  read the failing service's log:  $SCRIPT_NAME logs api 200   (or: logs db 200 / logs redis 200)"
    log_error "  api crash-looping on SECRET_KEY: $DOCKER_ENV_FILE carries a weak LEDGERSG_DOCKER_SECRET_KEY —"
    log_error "                                  config.settings.service requires >= 50 chars and no weak prefix;"
    log_error "                                  fix that line (or remove the file and re-run up to mint a fresh one)"
    log_error "  db never healthy:                the first-boot initdb chain aborted (a partial schema never boots) —"
    log_error "                                  the fail-closed reason is in: $SCRIPT_NAME logs db 200"
}

# 2.52.0: the next useful commands, printed after every boot — the
# health URL, the substrate bootstrap, the contained pytest lane, the
# database seams and the log tail. Pure echo; no state.
print_next_steps() {
    log_info "Next:"
    log_info "  health:    curl -s $API_URL   (or: $SCRIPT_NAME health --json)"
    log_info "  substrate: $SCRIPT_NAME seed   (the repo's own"
    log_info "             scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000,"
    log_info "             with the api container's log streamed as E2E_BACKEND_LOG — the"
    log_info "             verification token rides docker logs, never a host file)"
    log_info "  prove it:  $SCRIPT_NAME smoke  (health 200 + a demo login roundtrip)"
    log_info "  pytest:    $SCRIPT_NAME test   (the whole backend gate in a throw-away api"
    log_info "             container: the repo root read-only at /repo, the suite from"
    log_info "             /repo/apps/backend against ${POSTGRES_TEST_DB:-test_ledgersg_dev})"
    log_info "  database:  $SCRIPT_NAME db [${POSTGRES_TEST_DB:-test_ledgersg_dev}]  ·  $SCRIPT_NAME query 'SELECT count(*) FROM core.app_user'"
    log_info "  logs:      $SCRIPT_NAME logs api 200"
}

# ============================================================================
# SERVICE COMMANDS
# ============================================================================

stack_up() {
    # P337: the posture refusal comes FIRST — before the daemon probe,
    # before .docker.env is minted, before any container starts.
    refuse_published_api_on_loopback_passkeys
    require_daemon
    log_header "BOOTING THE CONTAINED BACKEND STACK"
    log_info "compose file: $COMPOSE_FILE (env: .docker.env — auto-generated)"
    log_info "services: db (ledgersg_dev + test_ledgersg_dev) · redis · api · celery · beat"
    log_info "profile:  config.settings.service (the Docker/script API entrypoint — DEBUG off; the SECRET_KEY comes from .docker.env)"
    log_info "boot order: db first boot runs the initdb chain (01-schema → ledgersg_dev · 02-test-db → test_ledgersg_dev · 03-app-role → the init-complete marker),"
    log_info "            db is healthy only once the marker exists, and api/celery/beat start only then — never against a half-provisioned database"
    if ! compose_cmd up -d --wait; then explain_up_wait_failure; exit 1; fi
    log_success "the stack is up and healthy"
    # P337: a published bind is refused unless the passkey flag is
    # explicitly off (the guard above) — the cloud instruction names both.
    log_info "API:        ${API_BASE}/api/v1/  (the published bind: ${LEDGERSG_DOCKER_API_BIND:-127.0.0.1} — a cloud host sets LEDGERSG_DOCKER_API_BIND=0.0.0.0 TOGETHER WITH LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK=0 + the real WEBAUTHN_RP_ID/WEBAUTHN_ORIGIN pair, DEPLOYMENT.md §12.11)"
    log_info "Health:     $API_URL"
    log_info "Off-host:   export LEDGERSG_API_URL=http://<host>:8000 — seed/smoke/health drive that endpoint"
    log_info "PostgreSQL: localhost:5432 — the SERVING role is ledgersg_app"
    log_info "             (least-privilege, FORCE RLS applies; the superuser never serves — A05)"
    log_info "             (the published bind: ${LEDGERSG_DOCKER_DB_BIND:-127.0.0.1} — set LEDGERSG_DOCKER_DB_BIND=0.0.0.0 for a cloud host)"
    log_info "Redis:      localhost:6379 (authenticated — the password is in .docker.env)"
    log_info "             (the published bind: ${LEDGERSG_DOCKER_REDIS_BIND:-127.0.0.1})"
    # 2.52.0: the health sweep runs ONCE at boot — a STALE volume (a
    # volume first booted on an older schema rung) is flagged here with
    # its remedy instead of at the first failing pytest run. Non-fatal:
    # `up --wait` above already gated the container healthchecks.
    run_health || log_warning "the stack is up but the health sweep FAILED — read the FAIL rows above before using it"
    print_next_steps
}

stack_down() {
    require_daemon
    log_header "STOPPING THE CONTAINED BACKEND STACK"
    compose_cmd down
    log_success "the stack is down (volumes kept — a full re-provision is: $SCRIPT_NAME reinit)"
}

# P94: the documented re-provision footgun (down -v destroys the data
# volumes and the initdb hook re-lands the schema on the next boot) made
# DELIBERATE — one named command instead of a raw compose invocation an
# agent must know to type.
stack_reinit() {
    # P337: the same posture refusal as `up` — reinit boots the stack too.
    refuse_published_api_on_loopback_passkeys
    require_daemon
    log_header "RE-PROVISIONING THE CONTAINED BACKEND STACK (down -v + up)"
    log_warning "this DESTROYS the postgres_data/redis_data volumes — the initdb hook re-lands the schema on boot"
    compose_cmd down -v
    if ! compose_cmd up -d --wait; then explain_up_wait_failure; exit 1; fi
    log_success "the stack is re-provisioned from database_schema.sql (both dev databases — fresh, so the P332 populated-database guard passes)"
    run_health || log_warning "the health sweep FAILED on the fresh volume — read the FAIL rows above"
    print_next_steps
}

# P94: the database interaction path the docs teach, as a command.
stack_db() {
    require_daemon
    local database="${1:-ledgersg_dev}"
    # P110: $DOCKER_TTY — an interactive session keeps -it; a piped
    # agent session runs the psql cleanly without a TTY.
    log_info "psql into ledgersg_db — database: $database (Ctrl-D to exit)"
    docker exec $DOCKER_TTY ledgersg_db psql -U ledgersg -d "$database"
}

stack_restart() {
    require_daemon
    log_header "RESTARTING THE CONTAINED BACKEND STACK"
    # P229: --wait gates the restart on the containers' own
    # healthchecks (the pre-fix sleep-3 raced a still-starting db).
    compose_cmd restart --wait
    log_success "the stack restarted (health-gated by --wait)"
    run_health || true
}

stack_status() {
    require_daemon
    log_header "CONTAINED BACKEND STACK STATUS"
    compose_cmd ps
    echo ""
    run_health || true
}

stack_logs() {
    require_daemon
    local service="${1:-}"
    local lines="${2:-50}"
    if [[ -n "$service" ]]; then
        compose_cmd logs --tail "$lines" "$service"
    else
        compose_cmd logs --tail "$lines"
    fi
}

run_health() {
    # P119: extra args forward to the health check (``health --json``
    # prints the machine-readable payload — the AI-agent contract)
    local extra_args=("$@")
    require_daemon
    log_header "CONTAINED BACKEND STACK HEALTH"
    local python_bin="python3"
    if [[ -x "$SCRIPT_DIR/.venv/bin/python" ]]; then
        python_bin="$SCRIPT_DIR/.venv/bin/python"
    fi
    # P106: the probe target rides the env-driven API base (the --api-url
    # flag the health check itself supports)
    local health_rc=0
    "$python_bin" "$HEALTH_CHECK" --api-url "$API_URL" "${extra_args[@]}" || health_rc=$?
    if [[ "$health_rc" -eq 1 ]]; then
        log_error "UNHEALTHY (exit 1) — act on the FAIL rows above:"
        log_error "  a stale-volume row: python3 scripts/apply_p332_rung.py (host-side, BOTH databases — the current v1.2.108 rung) or $SCRIPT_NAME reinit (DESTROYS the volumes)"
        log_error "  a not-found/unhealthy container: $SCRIPT_NAME up ; then $SCRIPT_NAME logs <service> 200"
    fi
    return "$health_rc"
}

run_smoke() {
    require_daemon
    log_header "CONTAINED BACKEND STACK SMOKE TEST"
    local health_code
    health_code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL" || echo "000")
    if [[ "$health_code" != "200" ]]; then
        log_error "health endpoint: $health_code (expected 200) — see: $SCRIPT_NAME logs api"
        exit 1
    fi
    log_success "health endpoint: 200"
    local login_code
    login_code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$SMOKE_LOGIN_URL" \
        -H "Content-Type: application/json" -d "$SMOKE_LOGIN_BODY" || echo "000")
    if [[ "$login_code" != "200" ]]; then
        log_error "login roundtrip: $login_code (expected 200)"
        log_warning "the demo substrate may not be seeded inside the container — the stack itself is healthy (exit 1 keeps the smoke decisive)"
        exit 1
    fi
    log_success "login roundtrip: 200 — an agent can interact with the API end-to-end"
}

# P98: the AI-agent ergonomics pair — the substrate SEED (the canonical
# demo book, bootstrapped through the published API port so the stack
# needs no host-side venv) and the MANAGE pass-through (arbitrary
# manage.py commands inside the api container). Together with up/smoke
# these make the contained stack a turnkey backend: `up && seed &&
# smoke` is a fully-working, data-carrying API an agent can drive with
# or without the frontend web app.
stack_seed() {
    require_daemon
    log_header "SEEDING THE CANONICAL DEMO SUBSTRATE (through the published API)"
    local health_code
    health_code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL" || echo "000")
    if [[ "$health_code" != "200" ]]; then
        log_error "health endpoint: $health_code — the stack must be up first: $SCRIPT_NAME up"
        exit 1
    fi
    local bootstrap="$SCRIPT_DIR/../../scripts/bootstrap_demo_substrate_session40.sh"
    if [[ ! -f "$bootstrap" ]]; then
        log_error "substrate bootstrap not found: $bootstrap"
        exit 1
    fi
    # the bootstrap is idempotent HTTP (register-or-login, reuse-what-exists)
    # and honours E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD for non-default credentials.
    # P106: the target is the env-driven API base (a cloud host's published
    # endpoint, or an off-host operator driving this stack's port).
    # 2.52.0: the verification-token channel. The bootstrap (P197) greps the
    # email-verify token out of ${E2E_BACKEND_LOG:-/tmp/backend.log}; in this
    # stack the token is printed by the api CONTAINER (the console email
    # backend), so the host file never carries it — the pre-refresh `seed`
    # died with "no verification token" on every fresh host. Stream the api
    # container's log into a private temp file for the bootstrap's lifetime
    # (the z-sandbox runner's own shape), then stop the streamer and remove
    # the file on BOTH outcomes. The operator's own E2E_BACKEND_LOG wins.
    local api_log=""
    api_log="$(mktemp "${TMPDIR:-/tmp}/ledgersg-api-log.XXXXXX")"
    # P334/F4: a Ctrl-C during the bootstrap must not leak the temp log —
    # the EXIT trap covers the seed window only (cleared on the normal path).
    # P335/A9: EXIT alone — bash runs the EXIT trap on a fatal signal too;
    # listing INT/TERM without an `exit` REPLACES the default terminate
    # action, so a SIGTERM addressed to this script was swallowed and the
    # seeding ran on (measured: exit 0 after the child finished).
    trap 'rm -f "$api_log"' EXIT
    local streamer_pid=""
    if [[ -z "${E2E_BACKEND_LOG:-}" ]]; then
        docker logs -f "$API_CONTAINER" > "$api_log" 2>&1 &
        streamer_pid=$!
        log_info "streaming docker logs $API_CONTAINER -> $api_log (the verification-token channel)"
    fi
    local seed_rc=0
    if [[ -n "${E2E_BACKEND_LOG:-}" ]]; then
        bash "$bootstrap" "$API_BASE" || seed_rc=$?
    else
        E2E_BACKEND_LOG="$api_log" bash "$bootstrap" "$API_BASE" || seed_rc=$?
    fi
    if [[ -n "$streamer_pid" ]]; then
        kill "$streamer_pid" 2>/dev/null || true
        wait "$streamer_pid" 2>/dev/null || true
    fi
    rm -f "$api_log"
    trap - EXIT INT TERM
    if [[ "$seed_rc" -ne 0 ]]; then
        log_error "the substrate bootstrap exited $seed_rc — read the lines above; the api log: $SCRIPT_NAME logs api 200"
        exit "$seed_rc"
    fi
    log_success "the demo substrate is seeded — a login roundtrip now works:"
    log_info "verify with: $SCRIPT_NAME smoke"
}

# P154: the agent's post-experiment RESTORE — the canonical compactor
# executed INSIDE the api container. An agent that drove experiments
# through the published API (documents, payments, returns) returns the
# demo book to the canonical 12-document substrate without a host venv:
# the compose mounts the repo-root scripts/ read-only at /repo-scripts,
# and the exec runs the compactor with the development settings module
# against the container's own DB connection. Idempotent (the compactor's
# own contract) and SAFE on the FILED class — statutory rows are never
# touched (the compactor's fodder doctrine + the §11e triggers).
stack_reset() {
    require_daemon
    log_header "RESETTING THE CANONICAL DEMO BOOK (the compactor, contained)"
    local compactor="/repo-scripts/compact_demo_substrate.py"
    if ! docker exec "$API_CONTAINER" test -f "$compactor"; then
        log_error "the compactor is not mounted at $compactor — the stack must be"
        log_error "rebuilt with the P230 compose (../../scripts:/repo-scripts:ro): $SCRIPT_NAME down && $SCRIPT_NAME up"
        exit 1
    fi
    docker exec \
        -e DJANGO_SETTINGS_MODULE=config.settings.development \
        "$API_CONTAINER" python "$compactor"
    log_success "the demo book is canonical again — verify the login roundtrip:"
    run_smoke
}

stack_manage() {
    require_daemon
    local args=("$@")
    if [[ ${#args[@]} -eq 0 ]]; then
        log_error "manage requires the subcommand — e.g. $SCRIPT_NAME manage 'showmigrations --list'"
        exit 1
    fi
    log_info "docker exec ledgersg_api python manage.py ${args[*]}"
    docker exec $DOCKER_TTY ledgersg_api python manage.py "${args[@]}"
}

# P102: the VERSION probe — the agent's "what am I running" answer
# after a git pull. Reports the schema FILE's version header (what a
# FRESH volume would boot), the expected domain-object count (the
# health probe's own pin), the compose stack's live state (when the
# daemon answers), and the API health endpoint. The stale-volume class
# (a volume that first booted on an older schema) is exactly the drift
# this surfaces: a live count that disagrees with the file's count
# means the volume predates the file.
stack_version() {
    log_header "VERSION — what this checkout would boot"
    local schema_file="$SCRIPT_DIR/database_schema.sql"
    local schema_version
    schema_version=$(grep -m1 -oE 'Version:[[:space:]]+[0-9]+\.[0-9]+\.[0-9]+' "$schema_file" 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' || echo "unknown")
    local expected_objects
    expected_objects=$(grep -oE '^EXPECTED_DOMAIN_OBJECTS = [0-9]+' "$HEALTH_CHECK" 2>/dev/null | grep -oE '[0-9]+' || echo "unknown")
    # P110: the policy count + the schema-MARKER probe join the drift
    # pair — an object-count match alone cannot name a same-count older
    # schema volume (35/117 held across v1.2.13-v1.2.18); the marker
    # column (gst.return.apportionment_rate, the v1.2.17+ P109 column)
    # dates the volume exactly.
    local expected_policies
    expected_policies=$(grep -oE '^EXPECTED_POLICIES = [0-9]+' "$HEALTH_CHECK" 2>/dev/null | grep -oE '[0-9]+' || echo "unknown")
    log_info "schema file:  v${schema_version} (database_schema.sql header — a fresh volume boots this)"
    log_info "domain objects: ${expected_objects} expected (check_docker_health.py's own pin)"
    log_info "policies:      ${expected_policies} expected (the same pin's pair)"
    log_info "api health:    $API_URL"
    # P201: the checkout's SHA + the live image's provenance pair — the
    # build-provenance drift detector. The compose invocation exports
    # the checkout SHA (the compose_cmd block above); the LIVE api
    # container's health body self-reports the SHA its image was built
    # from — a mismatch names the stale-image class (an `up` without a
    # rebuild after a git pull serves the OLD tree behind the NEW
    # checkout). Fail-soft on every leg: n/a outside a git tree, n/a
    # when the stack is down, unset when the image predates the knob.
    local checkout_sha
    checkout_sha=$(git -C "${SCRIPT_DIR}/../.." rev-parse HEAD 2>/dev/null || echo "n/a (not a git tree)")
    log_info "checkout:      ${checkout_sha} (git HEAD — the tree this script runs from)"
    if docker ps --format '{{.Names}}' 2>/dev/null | grep -q "^${API_CONTAINER}$"; then
        local live_provenance
        live_provenance=$(docker exec "${API_CONTAINER}" python -c "import json,urllib.request; b=json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/', timeout=5)); sha=b.get('build_sha') or 'unset (the image predates the P201 knob)'; print(f\"api image:     version={b.get('version','?')} build_sha={sha} (the health body's own claim)\")" 2>/dev/null || echo "api image:     n/a (the health probe did not answer)")
        log_info "${live_provenance}"
    else
        log_info "api image:     stack down (start it: $SCRIPT_NAME up)"
    fi
    if docker info >/dev/null 2>&1; then
        log_info "compose state:"
        (cd "$SCRIPT_DIR" && docker compose ps) || true
        # the LIVE count, straight from the running db container — the
        # drift detector (a stale volume answers an older count)
        if docker ps --format '{{.Names}}' 2>/dev/null | grep -q "^${DB_CONTAINER}$"; then
            local live_count
            live_count=$(docker exec "$DB_CONTAINER" psql -U ledgersg -d ledgersg_dev -tAc \
                "SELECT count(*) FROM information_schema.tables \
                 WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')" 2>/dev/null || echo "n/a")
            log_info "live db count:  ${live_count} (ledgersg_dev, the seven domain schemas)"
            if [[ "$live_count" =~ ^[0-9]+$ ]] && [[ "$live_count" != "$expected_objects" ]]; then
                log_warning "DRIFT — the volume carries ${live_count} objects, the schema file expects ${expected_objects}: a stale volume (reinit re-provisions from the file)"
            fi
            # P110: the live POLICY count + the schema MARKER — the
            # same-count-older-volume detector (35/117 held for six
            # schema versions; the marker column names the vintage).
            local live_policies live_marker
            live_policies=$(docker exec "$DB_CONTAINER" psql -U ledgersg -d ledgersg_dev -tAc \
                "SELECT count(*) FROM pg_policies" 2>/dev/null || echo "n/a")
            live_marker=$(docker exec "$DB_CONTAINER" psql -U ledgersg -d ledgersg_dev -tAc \
                "SELECT count(*) FROM information_schema.columns \
                 WHERE table_schema='gst' AND table_name='return' AND column_name='apportionment_rate'" 2>/dev/null || echo "n/a")
            log_info "live policies:  ${live_policies} (pg_policies)"
            if [[ "$live_policies" =~ ^[0-9]+$ ]] && [[ "$live_policies" != "$expected_policies" ]]; then
                log_warning "DRIFT — the volume carries ${live_policies} policies, the schema file expects ${expected_policies}: a stale volume (reinit re-provisions from the file)"
            fi
            if [[ "$live_marker" == "0" ]]; then
                log_warning "STALE SCHEMA — gst.return.apportionment_rate is absent: the volume predates v1.2.17 (the P109 apportionment batch). Apply the §13 ladder from docs/DEPLOYMENT.md or reinit to re-provision from the file"
            elif [[ "$live_marker" == "1" ]]; then
                log_info "schema marker:  apportionment_rate present (v1.2.17+)"
            fi
            # P229 (the v1.2.72 rung markers — the drift detector dates
            # the volume past the register-retirement rung): the
            # access-revocation cutoff column + the §15 reference-grant
            # shape. A stale volume missing either surfaces loudly here.
            local live_p229_column live_p229_grants
            live_p229_column=$(docker exec "$DB_CONTAINER" psql -U ledgersg -d ledgersg_dev -tAc \
                "SELECT count(*) FROM information_schema.columns \
                 WHERE table_schema='core' AND table_name='app_user' AND column_name='access_revoked_before'" 2>/dev/null || echo "n/a")
            # P230: the EXHAUSTIVE census — all TEN revoked privileges
            # (the pre-P230 probe sampled one per table: a partial
            # drift read healthy). app_user DELETE + the three DML
            # kinds on each of the three reference tables; the healthy
            # answer is ten pipe-joined falses.
            live_p229_grants=$(docker exec "$DB_CONTAINER" psql -U ledgersg -d ledgersg_dev -tAc \
                "SELECT has_table_privilege('ledgersg_app','core.app_user','DELETE') || '|' ||
                        has_table_privilege('ledgersg_app','core.currency','INSERT') || '|' ||
                        has_table_privilege('ledgersg_app','core.currency','UPDATE') || '|' ||
                        has_table_privilege('ledgersg_app','core.currency','DELETE') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_type','INSERT') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_type','UPDATE') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_type','DELETE') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_sub_type','INSERT') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_sub_type','UPDATE') || '|' ||
                        has_table_privilege('ledgersg_app','coa.account_sub_type','DELETE')" 2>/dev/null | tr -d '[:space:]' || echo "n/a")
            if [[ "$live_p229_column" == "0" ]]; then
                log_warning "STALE SCHEMA — core.app_user.access_revoked_before is absent: the volume predates v1.2.72 (the P229 register-retirement rung). Apply the §13 ladder from docs/DEPLOYMENT.md or reinit to re-provision from the file"
            elif [[ "$live_p229_column" == "1" ]]; then
                log_info "schema marker:  access_revoked_before present (v1.2.72+)"
            fi
            case "$live_p229_grants" in
                "f|f|f|f|f|f|f|f|f|f")
                    ;;
                *)
                    if [[ -n "$live_p229_grants" && "$live_p229_grants" != "n/a" ]]; then
                        log_warning "STALE GRANTS — the §15 reference-grant rung (v1.2.72) is absent: ledgersg_app still holds DML on the reference tables (${live_p229_grants}). Apply the §13 ladder or reinit"
                    fi
                    ;;
            esac
        else
            log_info "live db count:  stack not running (up boots it)"
        fi
    else
        log_warning "no docker daemon — the file-level truth above stands; the live count needs the daemon"
    fi
}

# P104/D1: the TEST entry — the contained suite the stack exists to
# serve (02-test-db.sh provisions test_ledgersg_dev at first boot; this
# is the consumer entry the AI agent uses to run the whole backend
# gate without any host-side venv). Runs pytest in a throw-away api
# container (docker compose run --rm auto-starts db+redis first); the
# dev dependency group installs inside that throw-away layer — the
# lean production image itself stays dev-dep-free. The DB overrides
# matter: DB_NAME is the suite's own test database (the P62 doctrine —
# the anchor's ledgersg_dev must NEVER be the pytest target) and
# DB_USER is the superuser (the suite's own posture — the app role
# force-RLSes every write).
# P307 (PR-4/FIX-2's own container lane): the eleven seam'd files
# (tests/_pg_seams.py) resolve their psql hosts through the
# TEST_PG_HOST seam — the contained suite now exports the seam family
# (TEST_PG_HOST=db + PGHOST=db for the rung-apply scripts) and
# installs postgresql-client in the throw-away layer so the seam's
# which() lane finds a psql. Pre-P307 those files hardcoded the
# author-sandbox loopback (127.0.0.1/localhost) and the p244-family
# psql path — unreachable from inside the container; the seam is the
# sanctioned interface the contained stack rides now (the same exports
# the z-sandbox mirror's runner carries, the p178 parity law's own
# container form).
# P339/A1 (the owner-credential seam): the suite's drill gates used to
# read the OWNER role's password from an exported PGPASSWORD (and three
# of them skipped without it) — this lane exports none, and its
# DB_PASSWORD is a per-volume random secret, so the pre-P339 contained
# run either skipped the p330/p332/p334 rehearsals or handed psql the
# literal sandbox default. The suite now takes the credential from its
# own settings.DATABASES (the DB_PASSWORD this lane exports) through
# tests/_pg_seams.owner_env(); nothing changes here — the lane's
# existing DB_USER/DB_PASSWORD pair is exactly what the seam reads.
stack_test() {
    require_daemon
    log_header "CONTAINED TEST SUITE (pytest in a throw-away api container)"
    # P110: a fresh host that runs `test` FIRST must not fail on a
    # missing .docker.env — mint it before reading the superuser
    # password out of it (the compose_cmd path does this; the bare
    # grep here did not).
    ensure_docker_env
    local db_password
    db_password=$(grep -oE '^LEDGERSG_DOCKER_DB_PASSWORD=.*' "$DOCKER_ENV_FILE" 2>/dev/null | cut -d= -f2)
    if [[ -z "$db_password" ]]; then
        log_error "could not read LEDGERSG_DOCKER_DB_PASSWORD from $DOCKER_ENV_FILE"
        exit 1
    fi
    log_info "the dev group + postgresql-client + git + ripgrep install inside the throw-away layer (the image stays lean)"
    # 2.52.0: the repo root, READ-ONLY at /repo — 92 test files resolve the
    # repo root as Path(__file__).parents[4] and walk docs/, scripts/ and
    # .github/; from /app (the backend-only mount) they died at collection
    # (IndexError) — the z-sandbox mirror's live-proven shape (its README,
    # "Running the suites inside the mirror"). The suite runs from
    # /repo/apps/backend; the dev extra installs from /app (the writable
    # bind mount — pip's egg-info cannot land on the read-only tree);
    # RUFF_CACHE_DIR keeps ruff's cache off it too (pytest's own cache
    # provider is disabled by pytest.ini's addopts).
    local host_repo_root=""
    host_repo_root="$(cd "${SCRIPT_DIR}/../.." && pwd)"
    compose_cmd run --rm \
        -v "${host_repo_root}:/repo:ro" \
        -w /repo/apps/backend \
        -e DB_NAME="${POSTGRES_TEST_DB:-test_ledgersg_dev}" \
        -e DB_USER=ledgersg \
        -e DB_PASSWORD="$db_password" \
        -e TEST_PG_HOST=db \
        -e PGHOST=db \
        -e RUFF_CACHE_DIR=/tmp/ruff-cache \
        api sh -c "apt-get update -qq && apt-get install -y -qq --no-install-recommends postgresql-client git ripgrep >/dev/null 2>&1 || { echo 'stack_test: apt-get could not install postgresql-client/git/ripgrep — aborting before the suite' >&2; exit 1; }; cd /app && pip install -q -e '.[dev]' && cd /repo/apps/backend && python -m pytest --reuse-db --no-migrations -q"
    log_success "the contained suite passed — the 02-test-db.sh database served its purpose"
}

# P104/D2: the SHELL entry — the interactive/agent path INTO the api
# container (the troubleshooting seam: a Django shell, psql through
# the app role, live-state probes). The stack must be up (the exec
# target is the running container).
# P110: TTY-agnostic (the $DOCKER_TTY seam) — a piped agent session
# runs `shell -c '<command>'` cleanly without a TTY.
stack_shell() {
    require_daemon
    if ! docker ps --format '{{.Names}}' 2>/dev/null | grep -q "^${API_CONTAINER}$"; then
        log_error "the api container is not running — start it first: $SCRIPT_NAME up"
        exit 1
    fi
    log_info "docker exec ${DOCKER_TTY:--it} ${API_CONTAINER} bash (exit to leave; the app role is DB_USER in the env)"
    # P229: the no-arg repair — the pre-fix `"${@:-}"` expanded to ONE
    # empty argument (`bash ''` → exit 127); with args it passes them
    # through verbatim (`shell -c 'pwd'`), without args it is a plain
    # interactive/reading shell (TTY-agnostic via $DOCKER_TTY).
    if [ "$#" -gt 0 ]; then
        docker exec $DOCKER_TTY "$API_CONTAINER" bash "$@"
    else
        docker exec $DOCKER_TTY "$API_CONTAINER" bash
    fi
}

# P110/E2: the QUERY one-shot — the agent's zero-ceremony psql probe.
# `query "SELECT 1"` runs a single statement inside the ledgersg_db
# container and prints the rows: no TTY, no interactive session, no
# manage.py ceremony. The default database is ledgersg_dev; `-d
# test_ledgersg_dev` (or any name) retargets it.
stack_query() {
    require_daemon
    local database="ledgersg_dev"
    if [[ "${1:-}" == "-d" ]]; then
        database="$2"
        shift 2
    fi
    if [[ $# -eq 0 ]]; then
        log_error "query requires the SQL — e.g. $SCRIPT_NAME query 'SELECT count(*) FROM core.app_user'"
        log_error "retarget the database with: $SCRIPT_NAME query -d test_ledgersg_dev '<SQL>'"
        exit 1
    fi
    log_info "psql (ledgersg_db, database: $database): $*"
    docker exec ledgersg_db psql -U ledgersg -d "$database" -c "$*"
}

# P110/E4: the UPDATE entry — the cloud agent's one-command upgrade
# path. git pull (ff-only: an agent must never surprise-merge), the
# image rebuild, `up -d --wait` (the volumes KEPT — a schema-file
# change needs the §13 ladder, named by the drift report that
# follows), then the version probe (the stale-volume detector).
stack_update() {
    # P337: the posture refusal BEFORE the pull — a refused combination
    # must not move the checkout either.
    refuse_published_api_on_loopback_passkeys
    require_daemon
    log_header "UPDATING THE CONTAINED BACKEND STACK (git pull --ff-only + rebuild + up)"
    log_info "the data volumes are KEPT — a schema-file change rides the §13 ladder (docs/DEPLOYMENT.md), never a silent re-load"
    # P179: the PG-major upgrade note — an existing postgres_data volume
    # initialised on the pre-P179 postgres:16-alpine image cannot boot
    # under the 17 binaries (the data directory's version check refuses
    # the mismatch); the db container crash-loops and the marker-gated
    # healthcheck surfaces it. The contained-stack path is `reinit` (the
    # dev databases are re-provisioned from database_schema.sql); the
    # data-preserving path is a dump/restore across the majors.
    log_warning "P179: the db image is postgres:17-trixie — a pre-P179 16 volume must reinit (or dump/restore across the majors): the 17 binaries refuse the 16 data directory"
    (cd "$SCRIPT_DIR/.." && git pull --ff-only) || {
        log_error "git pull --ff-only failed — local commits or a diverged remote; resolve manually (this entry never merges)"
        exit 1
    }
    compose_cmd build
    if ! compose_cmd up -d --wait; then explain_up_wait_failure; exit 1; fi
    log_success "the stack is updated and healthy"
    stack_version
    log_info "if the drift report names a stale volume, apply the §13 ladder from docs/DEPLOYMENT.md (or reinit to re-provision — DESTROYS data)"
}

show_help() {
    cat << EOF
LedgerSG Backend Contained-Stack Orchestrator (Docker Compose) — v2.16.0

USAGE:
    $SCRIPT_NAME [COMMAND]

COMMANDS:
    up                Boot the stack (db + redis + api + celery worker + beat), --wait for health
    down              Stop the stack (volumes kept)
    reinit            DESTROY the volumes and re-provision from database_schema.sql (down -v + up --wait)
    update            The one-command upgrade: git pull --ff-only + rebuild + up --wait + the drift
                      report (volumes KEPT — a schema change rides the §13 ladder, P110)
    db [DATABASE]     psql into ledgersg_db (default: ledgersg_dev; test_ledgersg_dev for the suite's DB)
    query [-d DB] SQL Run ONE psql statement inside ledgersg_db and print the rows — the agent's
                      zero-ceremony probe, no TTY needed (P110)
    seed              Seed the canonical demo substrate through the published API (idempotent;
                      honours E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD) — the agent-ergonomics companion to up
    manage CMD...     Run a manage.py command inside the api container (e.g. 'check', 'shell')
    version           The what-am-I-running probe: the schema file version + the expected
                      domain-object/policy counts + the live stack counts + the schema marker
                      (the stale-volume drift detector)
    restart           Restart the services
    status            docker compose ps + the health check
    logs [SVC] [N]    Tail logs (default: all services, 50 lines)
    health            tests/check_docker_health.py — all five services + the authenticated Redis PING
                      + both databases' existence (exit 0/1/2;
                      --json prints machine-readable output)
    smoke             health 200 + a login roundtrip (SMOKE_EMAIL/SMOKE_PASSWORD override the demo credentials)
    test              The contained pytest suite (a throw-away api container auto-starts db+redis; the dev
                      group installs in the throw-away layer — no host venv; P104/D1)
    shell [CMD...]    A bash shell inside the running api container (the agent/operator's
                      troubleshooting seam; the stack must be up; P104/D2; TTY-agnostic — P110)
    help              This help message

THE AI-AGENT TURNKEY PATH (P98 + P104 + P110):
    $SCRIPT_NAME up && $SCRIPT_NAME seed && $SCRIPT_NAME smoke
    → a fully-working, data-carrying API that an agent (or the
      web frontend) can drive — no host-side venv, no node_modules.
      `seed` streams the api container's log for the bootstrap's
      verification token (E2E_BACKEND_LOG) — nothing to prepare.
      The manual equivalent, against the published port:
        docker logs -f ledgersg_api > /tmp/backend.log 2>&1 &
        E2E_BACKEND_LOG=/tmp/backend.log \
          bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
    $SCRIPT_NAME test
    → the whole backend gate, contained — the stack SERVES the
      suite (02-test-db.sh's database), not just the API. The repo
      root is mounted read-only at /repo and the suite runs from
      /repo/apps/backend (the repo-relative tests need the monorepo
      layout); a STALE volume is named by `health` first — apply
      python3 scripts/apply_p332_rung.py host-side or reinit.
      P230: POSTGRES_TEST_DB=<name> retargets BOTH the provisioned
      database and the suite's DB_NAME (one source of truth).
    $SCRIPT_NAME query 'SELECT count(*) FROM core.app_user'
    → the zero-ceremony database probe (no TTY, no session).
    $SCRIPT_NAME update
    → the one-command upgrade (ff-only pull + rebuild + wait + drift report).

TTY-NOTE (P110): db/manage/shell pass docker exec -it ONLY when a TTY
    exists; piped/agent sessions run cleanly without one.

THE CLOUD DEPLOYMENT (P106 + P119):
    LEDGERSG_DOCKER_API_BIND=0.0.0.0 LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK=0 $SCRIPT_NAME up
    → the api publishes :8000 on every interface (front it with TLS /
      reverse proxy per DEPLOYMENT.md §12.2; the port itself is plain
      HTTP). P337: the passkey flag MUST accompany a published bind — the
      loopback-contained posture (the flag's default) is refused on a
      published api. A published api also needs the real
      WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN pair (DEPLOYMENT.md §12.11)
      through a compose override file — the orchestrator refuses the
      combination otherwise (exit 1, nothing started).
    LEDGERSG_DOCKER_DB_BIND=0.0.0.0 LEDGERSG_DOCKER_REDIS_BIND=0.0.0.0
    → P119: the db (5432) and redis (6379) ports publish the same way —
      for a cloud host whose AI agents operate the backend services
      DIRECTLY (psql as ledgersg_app, authenticated redis). The default
      is 127.0.0.1 (loopback-only, the least-privilege posture): each
      knob is a DELIBERATE per-service exposure — the db carries the
      minted app password from .docker.env, redis its requirepass.
    LEDGERSG_API_URL=http://<cloud-host>:8000 $SCRIPT_NAME seed|smoke|health
    → the agent-facing commands drive the PUBLISHED endpoint — operate
      a remote stack without editing this file.
    $SCRIPT_NAME health --json   (or: python tests/check_docker_health.py --json)
    → machine-readable health — the per-check rows + the exit code as
      one JSON object (the AI-agent contract; --self-test stays
      daemonless).

CONTAINED SERVICES (frontend apps/web excluded — run it natively per DEPLOYMENT.md §9):
    db      postgres:17-trixie   ledgersg_dev + test_ledgersg_dev (the SQL-First
                                 schema loads via the initdb hook, BOTH databases;
                                 the P179 17-family pin — glibc trixie, digest-pinned)
    redis   redis:7-alpine       cache + the celery queue (authenticated)
    api     built Dockerfile     Django on :8000 under config.settings.service (manage.py check first — never migrate)
    celery  built Dockerfile     the task worker
    beat    built Dockerfile     the DatabaseScheduler (the serving pair's other half, P94)

EXIT CONTRACT (health/smoke):
    0 ok · 1 failed · 2 skipped (no docker daemon — not a failure, not a pass)

EXAMPLES (the AI-agent path):
    $SCRIPT_NAME onboard                    # P145: up + seed + smoke + health in ONE call
    $SCRIPT_NAME up
    $SCRIPT_NAME seed
    $SCRIPT_NAME health && $SCRIPT_NAME smoke
    $SCRIPT_NAME reset                      # P154: the canonical-book restore (the compactor, contained)
    $SCRIPT_NAME logs api 100
    $SCRIPT_NAME db test_ledgersg_dev        # inspect the suite's database
    $SCRIPT_NAME test                        # the whole backend gate, contained (P104)
    $SCRIPT_NAME shell                       # bash inside the running api container
    $SCRIPT_NAME manage 'showmigrations --list'
    $SCRIPT_NAME manage shell               # a Django shell inside the container
    $SCRIPT_NAME version                     # the schema version + the live-count drift probe
    $SCRIPT_NAME reinit                      # re-provision from the schema (DESTROYS data)
    $SCRIPT_NAME down

FILES:
    Compose:      $COMPOSE_FILE
    Health check: $HEALTH_CHECK
    Schema init:  $SCRIPT_DIR/database_schema.sql (01) + docker-initdb/02-test-db.sh (the test DB)
    Substrate:    $SCRIPT_DIR/../../scripts/bootstrap_demo_substrate_session40.sh (the seed command)

EOF
}

# ============================================================================
# P145: ONBOARD — the one-command AI-agent path
# ============================================================================
# The seamless contained-backend onboarding for agents operating a fresh
# cloud host: boot the five-service stack (db + BOTH databases + redis +
# api + the celery pair), seed the canonical demo substrate, prove the
# login (the decisive smoke), and emit the machine-readable health
# contract — one command, the full "an agent can operate the backend
# without ever touching apps/web" journey.
stack_onboard() {
    log_header "ONBOARD — the one-command agent path (up + seed + smoke + health)"
    stack_up
    stack_seed
    run_smoke
    run_health --json
    log_success "onboarded — the contained backend is up, seeded, and verified"
}

# ============================================================================
# MAIN SCRIPT LOGIC
# ============================================================================

case "${1:-}" in
    up)      stack_up ;;
    onboard) stack_onboard ;;
    down)    stack_down ;;
    reinit)  stack_reinit ;;
    update)  stack_update ;;
    db)      shift; stack_db "${1:-}" ;;
    query)   shift; stack_query "$@" ;;
    seed)    stack_seed ;;
    reset)   stack_reset ;;
    manage)  shift; stack_manage "$@" ;;
    version) stack_version ;;
    restart) stack_restart ;;
    status)  stack_status ;;
    logs)    stack_logs "${2:-}" "${3:-50}" ;;
    health)  shift; run_health "$@" ;;
    smoke)   run_smoke ;;
    test)    stack_test ;;
    shell)   shift; stack_shell "$@" ;;
    help|--help|-h) show_help ;;
    "")
        log_error "No command specified"
        echo ""
        show_help
        exit 1
        ;;
    *)
        log_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
