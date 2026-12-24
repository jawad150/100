# Bespoke Bathroom UK Social Studio, hosted (for example on a subdomain).
# Needs these environment variables at runtime:
#   STUDIO_PASSWORD    the password people type to open the studio (at least 8 characters)
#   ANTHROPIC_API_KEY  the Anthropic API key research is billed to (set it in the host's dashboard)
# Mount a persistent disk at /data so briefs, the planner and the Brand Brain survive redeploys.
FROM node:22-slim

WORKDIR /app
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=4321 \
    STUDIO_HOSTED=1 \
    STUDIO_DATA_DIR=/data

COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-fund --no-audit

COPY . .
RUN mkdir -p /data

EXPOSE 4321
CMD ["node", "server.js"]
