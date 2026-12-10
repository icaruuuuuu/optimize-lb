from debian:bookworm

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-scapy \
    procps \
    net-tools \
    iputils-ping \
    iproute2 \
    bash \
    curl \
    tcpdump \
    tcpreplay\
    ethtool \
    iperf3 \
    && rm -rf /var/lib/apt/lists/*

COPY scripts /scripts

CMD /bin/bash
