FROM python:3.12-slim
WORKDIR /lab
COPY probes.py run_probes.py /lab/probes/
RUN install -d -m 0755 /lab/lab/fixtures
COPY --chown=0:0 --chmod=0600 read-control.txt /lab/lab/fixtures/
ENTRYPOINT ["python3", "-B", "probes/run_probes.py", "--read-control-only"]
