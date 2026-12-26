FROM python:3.13-slim

ARG ALLURE_VERSION=2.46.2

# psql — для сидов/отката хранилища; jre+allure — отчёт прямо в контейнере.
RUN apt-get update && apt-get install -y --no-install-recommends \
        postgresql-client curl ca-certificates unzip default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

# GitHub releases могут быть недоступны — дистрибутив берём с Maven Central.
RUN curl -fsSL \
      "https://repo1.maven.org/maven2/io/qameta/allure/allure-commandline/${ALLURE_VERSION}/allure-commandline-${ALLURE_VERSION}.zip" \
      -o /tmp/allure.zip \
    && unzip -q /tmp/allure.zip -d /opt \
    && ln -s "/opt/allure-${ALLURE_VERSION}/bin/allure" /usr/local/bin/allure \
    && rm /tmp/allure.zip

COPY project/src/app/requirements.txt /tmp/app-requirements.txt
COPY lab_02/tests/requirements.txt /tmp/test-requirements.txt
RUN pip install --no-cache-dir -r /tmp/app-requirements.txt -r /tmp/test-requirements.txt

WORKDIR /workspace
COPY project ./project
COPY lab_01 ./lab_01
COPY lab_02 ./lab_02

ENV ALLURE_NO_ANALYTICS=1
ENTRYPOINT ["bash", "lab_02/pipeline/entrypoint.sh"]
CMD ["all"]
