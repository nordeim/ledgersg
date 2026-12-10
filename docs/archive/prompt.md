# Execute a multi-phase workflow on a GitHub repo nordeim/ledgersg:

1. Refresh local workspace (git pull or git clone https://github.com/nordeim/ledgersg.git)
2. Read AGENTS.md, CLAUDE.md, README.md, Project_Architecture_Document.md, ledgersg_SKILL.md
3. Review docs/session_214.md, docs/REMEDIATION_PLAN_2026-12-05_P97.md, docs/REMEDIATION_2026-12-05_P97_REPORT.md, worklog.md, docs/session_215.md
4. Install and configure local PostgreSQL using repo docs (setup_pg_z.sh, skills/rootless-postgresql/SKILL.md, docs/DEPLOYMENT.md, docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md)
5. Audit and validate the codebase, especially recent changes, use repo's skills/ folder (refer to skills/skills-catalog.md)
6. Check mobile navigation menu for frontend web app; look for TailwindCSS v4 bugs; refer to docs/Tailwind-V4-Validation-Report.md and skills nextjs16-tailwind4, tailwind-patterns, agent-browser, tdd
7. Add vitest and playwright test suites by modifying config files
8. Review and validate the independent code audit reports docs/Independent_Code_Review_Audit_Report_2026-12-05_1.md and _2.md against the codebase
9. Create comprehensive remediation plan with detailed TODO list, validate it against the codebase, execute with TDD, save under docs/ with same naming convention
10. Capture screenshots of dev server, save under docs/screenshots/
11. Create .env.example matching codebase, include in git commit
12. Update relevant docs: DEPLOYMENT.md as step-by-step from git clone, API_CLI_Usage_Guide.md, promotional posters docs/ledgersg-poster_ds1.html and docs/ledgersg_poster_qw4.html, docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md
13. Improve Docker container deployment for backend services (PostgreSQL, Redis, backend API) by editing apps/backend/docker-compose.yml, docker-initdb/02-test-db.sh, backend_api_service_docker.sh, tests/check_docker_health.py
14. Update README.md, AGENTS.md, CLAUDE.md for alternative Docker deployment method
15. Update worklog.md in repo root, include in final commit and push
16. git commit and git push to git@github.com:nordeim/ledgersg.git using the SSH key and wrapper script docs/ssh_git_wrapper_v3.py, following docs/how-to-git-push-using-ssh-wrapper_SKILL.md
17. No new branches, all commits to main
18. skills/ folder excluded from code checking, testing, compilation
