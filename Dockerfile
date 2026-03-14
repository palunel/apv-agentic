FROM python:3.12-slim

ARG AWS_SECRET_ACCESS_KEY
ARG AWS_ACCESS_KEY_ID
ARG RELEASE_VERSION

ENV RELEASE_VERSION=$RELEASE_VERSION

RUN apt-get update && apt-get install -y --no-install-recommends \
    vim \
    gdal-bin \
    sudo \
    sudo curl unzip \
    && rm -rf /var/lib/apt/lists/*

RUN addgroup --system app && adduser --system --ingroup app -home /app app && \
    usermod -aG sudo app && \
    echo '%sudo ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers

WORKDIR /app

USER app

RUN mkdir -p ~/.config

RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" && \
    unzip awscliv2.zip && \
    ./aws/install -i ~/.local/aws-cli -b ~/.local/bin && \
    rm -rf aws awscliv2.zip

RUN mkdir -p ~/.config/pip

RUN echo "[global]" >> ~/.config/pip/pip.conf && echo "extra-index-url = https://pypi.org/simple" >> ~/.config/pip/pip.conf

RUN AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY} AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID} /app/.local/bin/aws codeartifact login --tool pip --repository pip-packages --domain autopv --domain-owner 127138097769 --region us-east-1

ENV PATH="/app/.local/bin:$PATH"
ENV PYTHONPATH="/app/.local/lib/python3.12/site-packages:$PYTHONPATH"

COPY . .

RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 27032

CMD ["gunicorn", "api:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:27032"]