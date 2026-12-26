# Контейнер захвата трафика (задание 5): tcpdump + curl внутри
# сети стенда — без sudo и доступа к хосту.
FROM alpine:3.21

RUN apk add --no-cache tcpdump curl jq coreutils

WORKDIR /work
COPY replay.sh entrypoint.sh ./
RUN chmod +x replay.sh entrypoint.sh

ENTRYPOINT ["sh", "/work/entrypoint.sh"]
