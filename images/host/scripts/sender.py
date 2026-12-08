#!/usr/bin/env python3
import argparse
import time
from scapy.all import (
    Ether, IP, TCP, Packet,
    LongField, IntField, ShortField,
    bind_layers, sendp, get_if_hwaddr
)

TYPE_TELEMETRY = 0x1234
TYPE_IPV4      = 0x0800


class Telemetry(Packet):
    name = "Telemetry"
    fields_desc = [
        LongField("h1_tx_ts", 0),       # 64 bits (microssegundos)
        LongField("h2_rx_ts", 0),       # 64 bits (preenchido no h2)
        IntField("s1_qdepth", 0),       # 32 bits (preenchido no s1)
        LongField("s1_ingress_ts", 0),  # 64 bits (preenchido no s1)
        LongField("s1_egress_ts", 0),   # 64 bits (preenchido no s1)
        ShortField("next_proto", TYPE_IPV4),  # 16 bits
    ]


# Vincula a camada customizada entre Ethernet e IPv4
bind_layers(Ether, Telemetry, type=TYPE_TELEMETRY)
bind_layers(Telemetry, IP, next_proto=TYPE_IPV4)


def send_flows(iface, dst_ip, dst_mac, num_flows, pkts_per_flow, interval):
    src_mac = get_if_hwaddr(iface)
    dst_port = 5001

    print(f"[h1] Enviando {num_flows} fluxos ({pkts_per_flow} pacotes/fluxo) para {dst_ip} via {iface}...")

    for flow_id in range(num_flows):
        src_port = 10000 + flow_id  # Porta de origem distinta por fluxo -> hash 50/50 no s1
        seq = 1

        for pkt_idx in range(pkts_per_flow):
            # Timestamp atual em microssegundos
            tx_ts = int(time.time() * 1_000_000)

            pkt = (
                Ether(src=src_mac, dst=dst_mac, type=TYPE_TELEMETRY)
                / Telemetry(h1_tx_ts=tx_ts, next_proto=TYPE_IPV4)
                / IP(dst=dst_ip)
                / TCP(sport=src_port, dport=dst_port, seq=seq, flags="PA")
                / f"flow={flow_id};pkt={pkt_idx}".encode()
            )

            sendp(pkt, iface=iface, verbose=False)
            seq += len(pkt[TCP].payload)

            if interval > 0:
                time.sleep(interval)

    print("[h1] Envio concluído.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sender Scapy com cabeçalho de telemetria para h1")
    parser.add_argument("--iface", default="eth0", help="Interface de rede de h1 (ex: h1-eth0)")
    parser.add_argument("--dst-ip", default="10.0.0.2", help="IP de destino (h2)")
    parser.add_argument("--dst-mac", default="00:00:00:00:00:02", help="MAC de destino (h2)")
    parser.add_argument("--flows", type=int, default=10, help="Quantidade de fluxos TCP")
    parser.add_argument("--pkts", type=int, default=5, help="Pacotes por fluxo")
    parser.add_argument("--interval", type=float, default=0.05, help="Intervalo entre pacotes (s)")
    args = parser.parse_args()

    send_flows(args.iface, args.dst_ip, args.dst_mac, args.flows, args.pkts, args.interval)
