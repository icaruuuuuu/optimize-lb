#!/usr/bin/env python3
import argparse
import csv
import os
import time
from scapy.all import (
    Ether, IP, TCP, Packet,
    LongField, IntField, ShortField,
    bind_layers, sniff
)

TYPE_TELEMETRY = 0x1234
TYPE_IPV4      = 0x0800


class Telemetry(Packet):
    name = "Telemetry"
    fields_desc = [
        LongField("h1_tx_ts", 0),
        LongField("h2_rx_ts", 0),
        IntField("s1_qdepth", 0),
        LongField("s1_ingress_ts", 0),
        LongField("s1_egress_ts", 0),
        ShortField("next_proto", TYPE_IPV4),
    ]


bind_layers(Ether, Telemetry, type=TYPE_TELEMETRY)
bind_layers(Telemetry, IP, next_proto=TYPE_IPV4)


def main():
    parser = argparse.ArgumentParser(description="Receptor Scapy de telemetria para h2")
    parser.add_argument("--iface", default="eth0", help="Interface de rede de h2 (ex: h2-eth0)")
    parser.add_argument("--output", default="/tmp/telemetry.csv", help="Caminho do arquivo CSV")
    args = parser.parse_args()

    file_exists = os.path.isfile(args.output) and os.path.getsize(args.output) > 0

    csv_file = open(args.output, mode="a", newline="")
    writer = csv.writer(csv_file)

    if not file_exists:
        writer.writerow([
            "h1_tx_ts",
            "h2_rx_ts",
            "s1_qdepth",
            "s1_ingress_ts",
            "s1_egress_ts",
            "src_ip",
            "dst_ip",
            "src_port",
            "dst_port",
            "tcp_seq",
        ])
        csv_file.flush()

    pkt_count = 0

    def handle_packet(pkt):
        nonlocal pkt_count
        if not pkt.haslayer(Telemetry):
            return

        # Timestamp de chegada em h2 (microssegundos)
        rx_ts = int(time.time() * 1_000_000)
        tel = pkt[Telemetry]

        src_ip = pkt[IP].src if pkt.haslayer(IP) else ""
        dst_ip = pkt[IP].dst if pkt.haslayer(IP) else ""
        src_port = pkt[TCP].sport if pkt.haslayer(TCP) else ""
        dst_port = pkt[TCP].dport if pkt.haslayer(TCP) else ""
        tcp_seq = pkt[TCP].seq if pkt.haslayer(TCP) else ""

        writer.writerow([
            tel.h1_tx_ts,
            rx_ts,
            tel.s1_qdepth,
            tel.s1_ingress_ts,
            tel.s1_egress_ts,
            src_ip,
            dst_ip,
            src_port,
            dst_port,
            tcp_seq,
        ])
        csv_file.flush()

        pkt_count += 1
        print(
            f"[h2] #{pkt_count} | sport={src_port} | qdepth={tel.s1_qdepth} | "
            f"s1_delta={tel.s1_egress_ts - tel.s1_ingress_ts} us"
        )

    print(f"[h2] Escutando em {args.iface} (EtherType 0x1234) -> {args.output}")
    try:
        sniff(
            iface=args.iface,
            filter=f"ether proto {hex(TYPE_TELEMETRY)}",
            prn=handle_packet,
            store=False,
        )
    except KeyboardInterrupt:
        print(f"\n[h2] Encerrado. Total de pacotes salvos: {pkt_count}")
    finally:
        csv_file.close()


if __name__ == "__main__":
    main()
