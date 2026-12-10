FROM day24-read-control:local
RUN apt-get update \
    && apt-get install -y --no-install-recommends bubblewrap socat ripgrep \
    && rm -rf /var/lib/apt/lists/*
COPY --chmod=0755 node /usr/local/bin/node
COPY node_modules/ /opt/node_modules/
COPY srt-deny-read.json srt-allow.json /lab/
RUN chmod 0644 /lab/lab/fixtures/read-control.txt
ENTRYPOINT ["node", "/opt/node_modules/@anthropic-ai/sandbox-runtime/dist/cli.js"]
