# What Railway runs: the site, with Chromium for the images and gh for asking GitHub.
FROM python:3.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium gh tini && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir boto3==1.*
# HOST lets the outside in, and turns the password on (see web/server.py). Chromium's own
# sandbox doesn't work inside a container; the only pages it opens are ours.
ENV HOST=0.0.0.0 CHROMIUM_FLAGS="--no-sandbox --disable-dev-shm-usage" PYTHONUNBUFFERED=1
WORKDIR /app
COPY draft draft
COPY web web
RUN useradd --create-home site
USER site
# tini clears up after Chromium, which leaves processes behind.
ENTRYPOINT ["tini", "--"]
CMD ["python", "web/server.py"]
