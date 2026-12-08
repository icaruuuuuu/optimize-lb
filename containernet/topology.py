#!/usr/bin/env python3
import os
import argparse
from time import sleep
from mininet.net import Containernet
from mininet.node import Controller, OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from customs import orchestrate


def create_nodes(net):
    nodes_dict = {}

    info('*** Adding Network Nodes (Switches and Docker Containers)\n')
    
    nodes_dict['s1'] = net.addDocker('s1', dimage='inetrm-bmv2', network_mode='none', volumes=["/tmp:/tmp"])
    nodes_dict['s2'] = net.addDocker('s2', dimage='inetrm-bmv2', network_mode='none', volumes=["/tmp:/tmp"])
    nodes_dict['s3'] = net.addDocker('s3', dimage='inetrm-bmv2', network_mode='none', volumes=["/tmp:/tmp"])
    nodes_dict['s4'] = net.addDocker('s4', dimage='inetrm-bmv2', network_mode='none', volumes=["/tmp:/tmp"])
    nodes_dict['h1'] = net.addDocker('h1', dimage='inetrm-host', ip='10.0.0.1', network_mode='none', volumes=["/tmp:/tmp"])
    nodes_dict['h2'] = net.addDocker('h2', dimage='inetrm-host', ip='10.0.0.2', network_mode='none', volumes=["/tmp:/tmp"])

    return nodes_dict

def create_links(net, nodes_dict):
    info('*** Linking topology\n')
    net.addLink(nodes_dict['s1'], nodes_dict['h1'], addr1='00:00:00:00:00:01', addr2='00:00:00:00:00:02')
    net.addLink(nodes_dict['s1'], nodes_dict['s2'], addr1='00:00:00:00:00:03', addr2='00:00:00:00:00:04')
    net.addLink(nodes_dict['s1'], nodes_dict['s3'], addr1='00:00:00:00:00:05', addr2='00:00:00:00:00:06')
    net.addLink(nodes_dict['s1'], nodes_dict['s4'], addr1='00:00:00:00:00:07', addr2='00:00:00:00:00:08')
    net.addLink(nodes_dict['s4'], nodes_dict['s2'], addr1='00:00:00:00:00:09', addr2='00:00:00:00:00:10')
    net.addLink(nodes_dict['s4'], nodes_dict['s3'], addr1='00:00:00:00:00:11', addr2='00:00:00:00:00:12')
    net.addLink(nodes_dict['s4'], nodes_dict['h2'], addr1='00:00:00:00:00:13', addr2='00:00:00:00:00:14')

def post_init(nodes_dict):
    info('*** Compiling P4, starting simple_switch in BMv2 nodes and orchestrating via custom scripts\n')
    
    bmv2_node = nodes_dict['s1']
    
    p4_source = "/tmp/compile/loadbalancer.p4"
    json_output = "loadbalancer.json"
    
    info('--> Compiling P4 for s1...\n')
    bmv2_node.cmd(f'p4c --target bmv2 --arch v1model {p4_source}')
    
    interfaces = [intf for intf in bmv2_node.intfNames() if intf != 'lo']
    
    if_args = " ".join([f"-i {idx}@{intf}" for idx, intf in enumerate(interfaces)])
    
    info('--> Starting simple_switch for s1...\n')
    bmv2_node.cmd(f'simple_switch --device-id 1 --thrift-port 9091 {if_args} {json_output} &')
    
    bmv2_node = nodes_dict['s2']
    
    p4_source = "/tmp/compile/passthrough.p4"
    json_output = "passthrough.json"
    
    info('--> Compiling P4 for s2...\n')
    bmv2_node.cmd(f'p4c --target bmv2 --arch v1model {p4_source}')
    
    interfaces = [intf for intf in bmv2_node.intfNames() if intf != 'lo']
    
    if_args = " ".join([f"-i {idx}@{intf}" for idx, intf in enumerate(interfaces)])
    
    info('--> Starting simple_switch for s2...\n')
    bmv2_node.cmd(f'simple_switch --device-id 2 --thrift-port 9092 {if_args} {json_output} &')
    
    bmv2_node = nodes_dict['s3']
    
    p4_source = "/tmp/compile/passthrough.p4"
    json_output = "passthrough.json"
    
    info('--> Compiling P4 for s3...\n')
    bmv2_node.cmd(f'p4c --target bmv2 --arch v1model {p4_source}')
    
    interfaces = [intf for intf in bmv2_node.intfNames() if intf != 'lo']
    
    if_args = " ".join([f"-i {idx}@{intf}" for idx, intf in enumerate(interfaces)])
    
    info('--> Starting simple_switch for s3...\n')
    bmv2_node.cmd(f'simple_switch --device-id 3 --thrift-port 9093 {if_args} {json_output} &')
    
    bmv2_node = nodes_dict['s4']
    
    p4_source = "/tmp/compile/reflux.p4"
    json_output = "reflux.json"
    
    info('--> Compiling P4 for s4...\n')
    bmv2_node.cmd(f'p4c --target bmv2 --arch v1model {p4_source}')
    
    interfaces = [intf for intf in bmv2_node.intfNames() if intf != 'lo']
    
    if_args = " ".join([f"-i {idx}@{intf}" for idx, intf in enumerate(interfaces)])
    
    info('--> Starting simple_switch for s4...\n')
    bmv2_node.cmd(f'simple_switch --device-id 4 --thrift-port 9094 {if_args} {json_output} &')
    

    orchestrate(nodes_dict, duration)
    return

def parse_arguments():
    parser = argparse.ArgumentParser(description="Containernet Topology")
    parser.add_argument('-t', '--time', type=int, default=60, help="Duration of monitoring")
    return parser.parse_args()

def main():
    args = parse_arguments()
    global duration 
    duration = args.time

    net = Containernet(controller=Controller)

    info('*** Adding Controller\n')
    net.addController('c0')

    nodes_dict = create_nodes(net)
    
    create_links(net, nodes_dict)

    info('*** Starting the network\n')
    net.start()    

    post_init(nodes_dict)

    info('*** Starting Mininet CLI\n')
    CLI(net)
    sleep(duration)

    info('*** Stopping the network\n')
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    main()
