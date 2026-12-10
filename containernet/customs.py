from time import sleep

def orchestrate(nodes_dict, duration):
    """ 
    Insert custom orchestration here.
    Nodes are called via nodes_dict['node_name']. Use the .cmd method to call bash commands.
    e.g.: nodes_dict['h1'].cmd(f"bash -c 'scripts/custom-script.sh {duration}'")
    """
    h1 = nodes_dict['h1']
    h2 = nodes_dict['h2']
    s1 = nodes_dict['s1']
    s2 = nodes_dict['s2']
    s3 = nodes_dict['s3']
    s4 = nodes_dict['s4']

    s1.cmd("echo 'set_queue_rate 20000' | simple_switch_CLI --thrift-port 9091")
    s2.cmd("echo 'set_queue_rate 10000' | simple_switch_CLI --thrift-port 9092")
    s3.cmd("echo 'set_queue_rate 10000' | simple_switch_CLI --thrift-port 9093")
    s4.cmd("echo 'set_queue_rate 20000' | simple_switch_CLI --thrift-port 9094")

    h2.cmd("arp -s 10.0.0.1 00:00:00:00:00:02")
    h1.cmd("arp -s 10.0.0.2 00:00:00:00:00:14")

    h1.cmd("sysctl -w net.ipv4.tcp_timestamps=0")
    h1.cmd("sysctl -w net.ipv4.tcp_window_scaling=0")
    h2.cmd("sysctl -w net.ipv4.tcp_timestamps=0")
    h2.cmd("sysctl -w net.ipv4.tcp_window_scaling=0")

    h1.cmd("ethtool -K h1-eth0 tx off rx off")
    h2.cmd("ethtool -K h2-eth0 tx off rx off")

    h1.cmd("tcpdump -i h1-eth0 -s0 -nn -e -l -w /tmp/dump-h1-$(date +'%Y%m%d_%H%M%S').pcap &")
    h2.cmd("tcpdump -i h2-eth0 -s0 -nn -e -l -w /tmp/dump-h2-$(date +'%Y%m%d_%H%M%S').pcap &")

    # h2.cmd("python3 scripts/receiver.py --iface h2-eth0 --output /tmp/telemetry.csv &")
    # h1.cmd("python3 scripts/sender.py --iface h1-eth0 --dst-ip 10.0.0.2 --dst-mac 00:00:00:00:00:14 &")

    h2.cmd("iperf3 -s >> /tmp/iperf-err &")
    sleep(1)
    h1.cmd("iperf3 -c 10.0.0.2 -J -P 3 -u -b 32M --logfile /tmp/h1-iperf-$(date +'%Y%m%d_%H%M%S').json >> /tmp/iperf-err &")

    sleep(int(duration/2))

    s2.cmd("echo 'set_queue_rate 3000' | simple_switch_CLI --thrift-port 9092")
    s3.cmd("echo 'set_queue_rate 9000' | simple_switch_CLI --thrift-port 9093")

    sleep(int(duration/5))

    s2.cmd("echo 'set_queue_rate 10000' | simple_switch_CLI --thrift-port 9092")
    s3.cmd("echo 'set_queue_rate 10000' | simple_switch_CLI --thrift-port 9093")

    sleep(int(duration/2 - duration/5))

    h1.cmd('killall -SIGINT tcpdump')
    h2.cmd('killall -SIGINT tcpdump iperf3')
    return
