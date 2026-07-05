# FROM postgis/postgis:16-3.5
FROM postgres:16
# FROM debian:stable-slim

USER root
RUN apt update && \
    apt upgrade -y && \
    apt install patroni -y && \
    apt install python3-pip -y && \
    apt install python3-etcd -y && \
    apt install vim -y && \
    apt install postgresql-16-pgvector && \
    mkdir /var/log/patroni

USER postgres

COPY patroni.yml /etc/patroni/patroni.yml

ENTRYPOINT ["patroni", "/etc/patroni/patroni.yml"]