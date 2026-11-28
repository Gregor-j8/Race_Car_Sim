FROM python:3.11.9-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

ENV VIRTUAL_ENV=/opt/venv
RUN python -m venv "$VIRTUAL_ENV"
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

WORKDIR /workspace

COPY constraints.txt requirements-torch.txt ./
RUN pip install --no-cache-dir -r requirements-torch.txt -c constraints.txt

COPY vendor/f1tenth_gym vendor/f1tenth_gym
COPY requirements.txt pyproject.toml README.md ./
COPY src src
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt

COPY . .

CMD ["python", "scripts/check_env.py"]
