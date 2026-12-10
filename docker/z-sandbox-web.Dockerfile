# P166 — the z-dev-sandbox web image: the web leg of the mirror.
# Mirrors docs/setup_leg_web.sh at BUILD time: Node 20 slim + npm ci
# (the lockfile's exact tree) + the code COPIED in. Playwright's
# chromium is a RUNTIME opt-in (the e2e runner needs it; the plain dev
# server does not) — the base image stays small for the common case.
FROM node:20-slim@sha256:5c5c1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1e1

ENV NODE_ENV=development \
    NEXT_TELEMETRY_DISABLED=1

WORKDIR /app

# The code lands at build — a rebuild after a git pull is the deploy.
COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# The dev server port (compose maps 3000:3000).
EXPOSE 3000

# Opt-in e2e leg: `docker build --build-arg WITH_PLAYWRIGHT=1` installs
# chromium + deps (~400MB) so the e2e suite runs inside the container.
ARG WITH_PLAYWRIGHT=0
RUN if [ "$WITH_PLAYWRIGHT" = "1" ]; then \
        npx playwright install --with-deps chromium; \
    fi

CMD ["sh", "-c", "npx next dev -p 3000 -H 0.0.0.0"]
