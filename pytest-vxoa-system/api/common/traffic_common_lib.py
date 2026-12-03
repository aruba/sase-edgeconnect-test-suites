import re
import time
import os
from logging import getLogger
from api.common.apmgm_dependency import *

Logger = getLogger(name=__name__)

class Iperf(object):
    """
    This class will have iperf client & server methods.
    """

    def get_iperf_parameters(self, **kwargs):
        """
        Description: Get the iperf common parameters for both client and server from **kwargs
                    and return iperf parameters string.
        :params kwargs: Common iperf parameters.
        :return (str) iperf parameter string for client/server. 
        """
        protocol = kwargs.get('protocol', 'TCP')
        interval = kwargs.get('interval', 10)
        port = kwargs.get('port', 5001)
        bind = kwargs.get('bind', None)
        server = kwargs.get("server", False)
        params = '-i {}'.format(int(interval))
        if not server:
            if protocol.upper() == "UDP":
                params += ' -u'
        if port is not None:
            params += ' -p {}'.format(str(port))
        if bind is not None:
            params += ' -B{}'.format(str(bind))
        return params

    def get_iperf_client_parameters(self, **kwargs):
        """
        Description: Get iperf client specific parameters from the **kwargs and return
                    iperf parameter string.
        :params kwargs: Client specific parameters.
        :return (str) iperf parameters string for client.
        """
        duration = kwargs.get('duration', 15)
        bidirectional = kwargs.get('bidirectional', False)
        bandwidth = kwargs.get('bandwidth', None)
        parallel = kwargs.get('parallel', 1)
        mss = kwargs.get("mss", None)
        params = ''
        if duration is not None:
            params += ' -t {}'.format(duration)
        if bandwidth is not None:
            params += ' -b {}'.format(bandwidth)
        if parallel is not None:
            params += ' -P {}'.format(parallel)
        if bidirectional is True:
            params += ' -d'
        if mss is not None:
            params += ' -M {}'.format(mss)
        return params

    def find_pid(self, session, port):
        """
        Description: Find the iperf procces ID and return the pid.

        :param  session: Host object where to find the iperf process
        :param  port: port in which iperf client/server listening/connected to.
        :return (str) proccess ID.
        """
        output = session.execute('ps -ef | grep iperf')
        for line in output.split('\n'):
            pid = re.search('\s+(\d+).*-p\s+' + str(port), line)
            if pid:
                return pid.group(1)

    def start_iperf_server(self, session, **kwargs):
        """
        Description: To start iperf server on the given session.

        :param session: Host handler obeject where to start the iperf server.
        :param kwargs: Iperf server optional arguments.
        :return None
        """
        port = kwargs.get('port', None)
        protocol = kwargs.get('protocol', 'TCP')
        # duration = kwargs.get("duration")
        cmd = 'iperf3 -s '
        try:
            self.stop_iperf(session, port=port)
            params = self.get_iperf_parameters(**kwargs)
            if len(params) > 0:
                cmd += params
            server_report_file = 'iperf_server_report_' + str(port)
            cmd += ' --logfile ' + server_report_file + ' &'
            Logger.info("#########################################################################################")
            Logger.info("##                              IPerf test: {}                                       "
                        "  ##".format(protocol))
            Logger.info("#########################################################################################")
            Logger.info("IPERF SERVER: {}".format(cmd))
            session.execute(cmd)
        except Exception as error:
            raise Exception("Could not start Iperf server. Got exception: {}".format(error))

    def start_iperf_client(self, session, **kwargs):
        """
        Description: To start iperf client in the given session.

        :param  session:Host handler obeject where to start the iperf client.
        :param  kwargs:Iperf client optional arguments.
        :return (str): iper client report.
        """
        port = kwargs.get('port', None)
        protocol = kwargs.get('protocol')
        server_ip = kwargs.get('server_ip')
        duration = kwargs.get('duration')
        cmd = 'iperf3 -c {} '.format(server_ip)
        try:
            params = self.get_iperf_parameters(**kwargs)
            if len(params) > 0:
                cmd += params
            client_params = self.get_iperf_client_parameters(**kwargs)
            if len(client_params) > 0:
                cmd += client_params
            client_report_file = 'iperf_client_report_' + str(port)
            cmd += ' --logfile ' + client_report_file + ' &'
            Logger.info("IPERF CLIENT: {}".format(cmd))
            session.execute(cmd)
            client_pid = self.find_pid(session, port)
            if client_pid != None:
                Logger.info("CLIENT IPERF PID: {}".format(client_pid))
                # time.sleep(duration)
        except Exception as error:
            raise Exception("Could not start Iperf client. Got exception: {}".format(error))

    def stop_iperf(self, session, **kwargs):
        """
        Description: Stop the iperf process by killing the pid.

        :param session: Host handler where to stop iperf.
        :param kwargs: Port (int) -port which the iperf is listening/connected to.
        :return None
        """
        port = kwargs.get('port', None)
        # delete_report = kwargs.get('delete_report', True)
        iperf_pid = self.find_pid(session, port)
        if iperf_pid is not None:
            session.execute('kill -9 {}'.format(iperf_pid))
            # response = session.execute("cat iperf_server_report_" + str(port))
            # Logger.info("SERVER REPORT: \n {}".format(response))
        # if delete_report:
        #     session.execute('rm -rf ' + 'iperf_server_report_' + str(port))
        #     session.execute('rm -rf ' + 'iperf_client_report_' + str(port))

    def start_traffic(self, server_handler, client_handler, **kwargs):
        """
        Description: Start iperf server and client based on the given parameters.

        :param  server_handler: Host object where to start the iperf server.
        :param  client_handler: Host object where to start the iperf client.
        :param  kwargs: Optional arguments passed to start_iperf_server and start_iperf_client.
        :return: (str) Iperf client report.
        """
        # port = kwargs.get('port', None)
        # server_ip = kwargs.get('server_ip')
        # client_ip = kwargs.get('client_ip')
        # duration = kwargs.get('duration')
        # bidirectional = kwargs.get('bidirectional', False)
        # bandwidth = kwargs.get('bandwidth', None)
        # parallel = kwargs.get('parallel')
        server_bind = kwargs.get('server_bind')
        client_bind = kwargs.get('client_bind')
        self.start_iperf_server(server_handler, bind=server_bind, server=True, **kwargs)
        self.start_iperf_client(client_handler, bind=client_bind, **kwargs)

    def stop_traffic(self, server_handler, client_handler, **kwargs):
        """
        Description: Stop the iperf client & server process and shows the server report.
        :param  server_handler: Host object where to start the iperf server.
        :param  client_handler: Host object where to start the iperf client.
        """
        try:
            # client_report = kwargs.get('client_report', None)
            port = kwargs.get('port')
            server_report_file = 'iperf_server_report_' + str(port)
            client_report_file = 'iperf_client_report_' + str(port)
            self.stop_iperf(server_handler, port=port)
            # self.stop_iperf(client_handler, port=port)
            time.sleep(10)
            server_report = server_handler.execute('cat ' + server_report_file)
            Logger.info("SERVER REPORT: \n {}".format(server_report))
            server_handler.execute('rm -rf ' + server_report_file)
            client_handler.execute('rm -rf ' + client_report_file)
            return server_report
        except Exception as error:
            raise Exception("Stop traffic failed due to : {}".format(error))
        finally:
            server_handler.execute('rm -rf ' + server_report_file)

    # def get_report(self, output):
    #     """
    #     Description: Fetch the iperf report from the given iperf client/server response.
    #
    #     :param  output(str) :iperf client/server response.
    #     :return dict {'data': <total bytes transferred>, 'bandwidth': <total bandwidth>}
    #     """
    #     result = {}
    #     response = output.split('/n')
    #     data = response[-1]
    #     pattern = '\s(\d+.MBytes)\s*((\d+\.|\d+)\d*.Mbits\/sec)|\s(\d+.KBytes)\s*((\d+\.|\d+)\d*.Kbits\/sec)'
    #     output = re.search(pattern, data)
    #     if output:
    #         result['data'] = output.group(1)
    #         result['bandwidth'] = output.group(2)
    #     return result

class ping(object):
    """
    This class contains methods for ping tests.
    """

    def ping_test(self, session, host, **kwargs):
        """
        Ping test from the TG
        """
        count = kwargs.get("count", "20")
        interval = kwargs.get("interval", None)
        pkt_size = kwargs.get("pkt_size", "64")
        pmtu_discovery = kwargs.get("pmtu", False)
        df_bit = kwargs.get("df", False)#Not applicable
        try:
            session.execute("rm -rf ping_test_report_{}".format(pkt_size))
            if interval is None:
                cmd = "ping {} -c {} -s {}".format(host, count, pkt_size)
            elif interval is not None:
                cmd = "ping {} -c {} -s {} -i {}".format(host, count, pkt_size, interval)
            elif pmtu_discovery:
                Logger.info("PING test with PMTUD")
                cmd = "ping {} -c {} -s {} -M want".format(host, count, pkt_size)
            elif df_bit:
                Logger.info("PING test with DF bit set")
                cmd = "ping {} -c {} -s {} -M do".format(host, count, pkt_size)
            Logger.info("############################################################################################")
            Logger.info("####                       PING TEST- for packet size {}                              ####"
                        .format(pkt_size))
            Logger.info("############################################################################################")
            session.execute(cmd + " > ping_test_report_{} &".format(pkt_size))
            if interval is None:
                time.sleep(20)
            else:
                time.sleep(int(count) * int(interval))
            data = session.execute("cat ping_test_report_{}".format(pkt_size))
            Logger.info("PING TEST REPORT: \n {}".format(data))
            pattern = r'(\d+)\spackets\stransmitted\,\s(\d+)\sreceived\,\s(\d+\%)\spacket\sloss'
            response = re.search(pattern, data)
            assert((response.group(1) == response.group(2)) and (response.group(3) == "0%"),
                   "Ping test verification with packet size {} failed!!.".format(pkt_size))
        except Exception as error:
            raise Exception("Ping test execution failed due to: {}".format(error))
        finally:
            for size in pkt_size:
                session.execute("rm -rf ping_test_report_{}".format(size))

class check_flow(object):
    """
    This class contains methods to get flow details, verify.
    """
    def getFlowDetailRest(self, sp, **kwargs):
        src_ip = kwargs.get("src_ip")
        dst_ip = kwargs.get("dst_ip")
        port = kwargs.get("port", None)
        Logger.info("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        Logger.info(flows)
        if port is None:
            flow = [x for x in flows if src_ip == x[9] and dst_ip == x[16]][0]
        else:
            flow = [x for x in flows
                    if str(port) in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        # Logger.info("Actual Flow Detail Rest info: %s" % details)
        return details

    def generate_flow_data(self, **kwargs):
        """
        To generate flow data to verify

        Route: [{'Map Name': 'map1'}, {'Priority in Map': 'default'}, {'Overlay': ''}, {'Configured Tx Action': 'a2b'},
                {'Tx Action': 'a2b'}, {'Rx Action': 'a2b'}, {'Tx Reason': 'primary'},
                {'Application First Pkt': 'Icmp (port-protocol)'}, {'Application': 'Icmp (port-protocol)'},
                {'Application Group': 'Network_Services'}, {'Traffic Category': 'Undetermined'}, {'Protocol': 'icmp'},
                {'Using Stale Map Entry': 'No'}, {'Flow Direction': 'Outbound'}, {'Switched interface': ''},
                {'Ingress interface': 'lan0'}, {'Egress interface': 'wan0'}, {'Flow Redirected From': ''},
                {'Auto-opt Status': 'Auto Routed'}, {'Auto-opt Transit Node': ''}, {'LAN-side VLAN': 'None'},
                {'Subnet': '<redacted-ip>/24 (50) (Non-Local)  rnid 1970526'}, {'WAN routing': 'a2b'},
                {'LAN routing': 'lan0'}]
        """
        data = []
        map_name = kwargs.get("Map Name", None)
        tunnel_name = kwargs.get("tunnel_name", None)
        protocol = kwargs.get("protocol", None)
        ingress_intf = kwargs.get("ingress_intf", None)
        egress_intf = kwargs.get("egress_intf", None)
        lan_vlan = kwargs.get("lan_vlan", None)
        if map_name is not None: data.append({'Map Name': map_name})
        if tunnel_name is not None:
            data.append({'Configured Tx Action': tunnel_name})
            data.append({'Tx Action': tunnel_name})
            data.append({'Rx Action': 'a2b'})
            data.append({'WAN routing': 'a2b'})
        if protocol is not None: data.append({'Protocol': protocol})
        if ingress_intf is not None: data.append({'Ingress interface': ingress_intf})
        if egress_intf is not None: data.append({'Egress interface': egress_intf})
        if lan_vlan is None:
            data.append({'LAN-side VLAN': 'None'})
        else:
            data.append({'LAN-side VLAN': lan_vlan})
        return data

    def verify_flow_details(self, **kwargs):
        sp = kwargs.get("sp")
        src_ip = kwargs.get("src_ip")
        dst_ip = kwargs.get("dst_ip")
        map_name = kwargs.get("Map Name", None)
        tunnel_name = kwargs.get("tunnel_name", None)
        protocol = kwargs.get("protocol", None)
        ingress_intf = kwargs.get("ingress_intf", None)
        egress_intf = kwargs.get("egress_intf", None)
        lan_vlan = kwargs.get("lan_vlan", None)
        port = kwargs.get("port", None)
        actual_data = self.getFlowDetailRest(sp, src_ip=src_ip, dst_ip=dst_ip, port=port)
        Logger.info("Actual Flow Data: \n{}".format(actual_data))
        exp_data = self.generate_flow_data(**kwargs)
        Logger.info("Expected Flow Data: \n{}".format(exp_data))
        general = kwargs.get("general", True)
        if general:
            data = actual_data["General"]["Route"]
            for entry in exp_data:
                for key, value in entry.items():
                    if key not in data.keys() or value not in data.values():
                        Logger.info("{} not found in actual data.".format(entry))
                        assert_false("Flow verification for general-failed for in flow details")

class TrafficTest(Iperf, ping, check_flow):

    def traffic_test(self, **kwargs):
        client = kwargs.get("client")
        server = kwargs.get("server")
        client_ip = kwargs.get("client_ip")
        server_ip = kwargs.get("server_ip")
        appliances = kwargs.get("appliances")
        tunnel_name = kwargs.get("tunnel_name")
        protocol = kwargs.get("protocol", "icmp")
        ingress_intf = kwargs.get("ingress_intf", "lan0")
        egress_intf = kwargs.get("egress_intf", "wan0")
        lan_vlan = kwargs.get("lan_vlan", None)
        port = kwargs.get("port")
        Logger.info("########### Starting traffic tests  ###########")
        self.ping_test(client, server_ip)
        # self.getFlowDetailRest(appliances[0], src_ip=client_ip, dst_ip=server_ip)
        self.ping_test(client, server_ip, pkt_size="500")
        self.ping_test(client, server_ip, pkt_size="1000")
        self.ping_test(client, server_ip, pkt_size="1500")
        self.ping_test(client, server_ip, pkt_size="3000")
        self.ping_test(client, server_ip, pmtu=True)
        self.verify_flow_details(sp=appliances[0], src_ip=client_ip, dst_ip=server_ip, tunnel_name=tunnel_name,
                                 protocol=protocol, ingress_intf=ingress_intf, egress_intf=egress_intf,
                                 lan_vlan=lan_vlan)
        
        self.start_traffic(server, client, port=port, server_bind=server_ip, client_bind=client_ip,
                           server_ip=server_ip, duration=90)
        self.verify_flow_details(sp=appliances[0], src_ip=client_ip, dst_ip=server_ip, tunnel_name=tunnel_name,
                                 protocol="tcp", ingress_intf=ingress_intf, egress_intf=egress_intf,
                                 lan_vlan=lan_vlan, port=port)
        self.stop_traffic(server, client, port=port)
        self.start_traffic(server, client, port=port+1, server_bind=server_ip, client_bind=client_ip,
                           server_ip=server_ip, protocol="UDP", duration=90)
        self.verify_flow_details(sp=appliances[0], src_ip=client_ip, dst_ip=server_ip, tunnel_name=tunnel_name,
                                 protocol="udp", ingress_intf=ingress_intf, egress_intf=egress_intf,
                                 lan_vlan=lan_vlan, port=port+1)
        self.stop_traffic(server, client, port=port + 1)
