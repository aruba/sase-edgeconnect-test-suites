#!/usr/bin/python

import os
import sys
from threading import Thread
import argparse

# globals
iperfcmd = 'iperf'

def main(argv = None):
    # command line
    argv = sys.argv
    mode = ''

    if len(argv) >= 2:
        mode = argv[1]
    else:
        usage()

    parser = argparse.ArgumentParser()
    parser.add_argument('-s', action='store_true')
    parser.add_argument('-u', action='store_true', default=False, dest='udp')
    parser.add_argument('-c', dest='serverip', type=str)
    parser.add_argument('-b', dest='bandwidth', type=str)
    parser.add_argument('--ports', type=str, help='a list of comma separated values')
    parser.add_argument('-t','--time', type=int, metavar='#', dest='duration', default=9010,
                        help='time in minutes to transmit for(default is 9010 minutes)')
    args=parser.parse_args()
    udp = args.udp

    serverip = args.serverip
    bandwidth = args.bandwidth
    portstr = args.ports
    ports = portstr.split(',') 
 
    # start
    if mode == '-s':
        startServer(ports, udp)
    elif mode == '-c':
        startClient(serverip, ports, args.duration, udp, bandwidth)
    else:
        usage()

def usage():
    print ('Please specify mode: -s for server -or- -c for client.\nE.g. trgen.py -s')
    sys.exit(0)

# Thread to exec a system command on shell
class Iperf(Thread):
    def __init__(self, cmd):
        Thread.__init__(self)
        self.cmd = cmd

    def run(self):
        os.system(self.cmd)

def startServer(ports, udp):
    if udp == True:
        for port in ports:
            doiperf([ '-s', '-u', '-p', port ])   
    else:
        for port in ports:
            doiperf([ '-s', '-p', port ]) 

def startClient(serverip, ports, duration, udp, bandwidth):
    duration *= 60
    dstr = str(duration)

    if udp == True:
        for port in ports:
            doiperf([ '-c', serverip, '-u', '-b', bandwidth, '-p', port, '-t', dstr ])
    else:
        for port in ports:
            doiperf([ '-c', serverip, '-p', port, '-t', dstr ])

# fires command shell thread
def doiperf(args):
    args[:0] = [ iperfcmd ]
    cmd = ' '.join(args)
    print(("running = ", cmd))
    Iperf(cmd).start()

# Hook for main()
if __name__ == "__main__":
    main()
