# One image for all sides. Only --plugin-dir turns the plugin on.
ARG BASE
FROM ${BASE}
LABEL shaztack.benchmark=slopcodebench
USER root
RUN git config --system user.name bench \
    && git config --system user.email bench@example.com \
    && git config --system init.defaultBranch main \
    && git config --system --replace-all safe.directory "*"
# The agent can use them to look at JSON and processes.
RUN apt-get update && apt-get install -y --no-install-recommends jq procps && rm -rf /var/lib/apt/lists/*
COPY plugins /opt/plugins
COPY --chmod=755 session.py /opt/bench/session.py
RUN chmod -R a+rX /opt/plugins
USER agent
