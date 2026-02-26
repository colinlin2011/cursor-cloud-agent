FROM python:3.12-slim AS python-base
WORKDIR /app
COPY pyproject.toml .
COPY agent/ agent/
RUN pip install --no-cache-dir .
CMD ["agent", "demo"]

FROM node:22-slim AS node-base
WORKDIR /app
COPY package.json pnpm-lock.yaml* ./
RUN corepack enable && pnpm install --frozen-lockfile 2>/dev/null || pnpm install
COPY tsconfig.json .
COPY src/ src/
RUN pnpm build
CMD ["node", "dist/index.js"]
