/* -*- P4_16 -*- */
#include <core.p4>
#include <v1model.p4>

const bit<9> PORT_S2 = 2;
const bit<9> PORT_S3 = 3;
const bit<9> PORT_H2 = 4;
const bit<9> PORT_S1 = 1;

struct metadata { }
struct headers  { }

parser MyParser(packet_in packet,
                out headers hdr,
                inout metadata meta,
                inout standard_metadata_t standard_metadata) {
    state start {
        transition accept;
    }
}

control MyVerifyChecksum(inout headers hdr, inout metadata meta) {
    apply { }
}

control MyIngress(inout headers hdr,
                  inout metadata meta,
                  inout standard_metadata_t standard_metadata) {
    apply {
        // Tráfego de ida vindo de s2 ou s3 -> encaminha para h2
        if (standard_metadata.ingress_port == PORT_S2 ||
            standard_metadata.ingress_port == PORT_S3) {
            standard_metadata.egress_spec = PORT_H2;
        }
        // Tráfego de volta vindo de h2 -> vai direto pelo link com s1
        else if (standard_metadata.ingress_port == PORT_H2) {
            standard_metadata.egress_spec = PORT_S1;
        } else {
            mark_to_drop(standard_metadata);
        }
    }
}

control MyEgress(inout headers hdr,
                 inout metadata meta,
                 inout standard_metadata_t standard_metadata) {
    apply { }
}

control MyComputeChecksum(inout headers hdr, inout metadata meta) {
    apply { }
}

control MyDeparser(packet_out packet, in headers hdr) {
    apply { }
}

V1Switch(
    MyParser(),
    MyVerifyChecksum(),
    MyIngress(),
    MyEgress(),
    MyComputeChecksum(),
    MyDeparser()
) main;
