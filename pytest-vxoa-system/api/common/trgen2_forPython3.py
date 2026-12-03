#!/usr/bin/python

import os
import sys
from threading import Thread
import argparse

# globals
tperfcmd = 'tcpperf'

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
    parser.add_argument('-c', dest='serverip', type=str)
    parser.add_argument('-r', dest='bandwidth', type=str)
    parser.add_argument('-e', dest='endbyte', type=str)
    parser.add_argument('-i', dest='seed', type=str)
    parser.add_argument('-tw', dest='tcpwindow', type=str)
    parser.add_argument('-p', dest='port', type=str, help='a list of comma separated values')
    parser.add_argument('-d', dest='duration', type=str, metavar='#', default=120,
                        help='time in seconds to transmit for(default is 120 seconds)')
    parser.add_argument('-n', dest='number', type=str)
    args=parser.parse_args()

    serverip = args.serverip
    bandwidth = args.bandwidth
    duration = args.duration    
    endbyte = args.endbyte
    ports = args.port
    ports = ports.split(',')
    seed = args.seed
    tcpwindow = args.tcpwindow
    number = args.number
 
    # start
    if mode == '-s':
        startServer(ports)
    elif mode == '-c':
        startClient(serverip, ports, duration, bandwidth, endbyte, seed, tcpwindow, number)
    else:
        usage()

def usage():
    print ('Please specify mode: -s for server -or- -c for client.\nE.g. trgen2.py -s')
    sys.exit(0)

# Thread to exec a system command on shell
class TcpPerf(Thread):
    def __init__(self, cmd):
        Thread.__init__(self)
        self.cmd = cmd

    def run(self):
        os.system(self.cmd)

def startServer(ports):
    #print ( "Args: Port={0}".format(port))
    for port in ports:
        dotcperf([ '-s', port ]) 

def startClient(serverip, ports, duration, bandwidth, endbyte, seed, tcpwindow, number):
    #duration *= 60
    dstr = duration
    bwstr = bandwidth
    ebstr = endbyte
    nbstr = number
    #print ("Args: IP={0}, Port={1}, Duration={2}, BW={3}, Time={4}".format(serverip, port, duration, bandwidth, endbyte))
    for port in ports:
        if tcpwindow:
            dotcperf([ '-c', serverip, port, '-d', dstr, '-r', bwstr, '-e', ebstr, '-i', seed, '-tw', tcpwindow, '-n', nbstr])
        else:
            dotcperf([ '-c', serverip, port, '-d', dstr, '-r', bwstr, '-e', ebstr, '-i', seed, '-n', nbstr])

# fires command shell thread
def dotcperf(args):
    args[:0] = [ tperfcmd ]
    cmd = ' '.join(args)
    print(("running = ", cmd))
    TcpPerf(cmd).start()

# Hook for main()
if __name__ == "__main__":
    main()
