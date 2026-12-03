from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_dns_proxy_temp import SystemVxoaVrfDNSProxyTemp
from templates.vxoa.system_vxoa_interface_passthrough_shaping_temp import SystemVxoaIntPassthroughShapeTemp

class SystemVxoaVrfDNSProxyOpcodeTemp(SystemVxoaVrfDNSProxyTemp, SystemVxoaIntPassthroughShapeTemp, FlowsHelpers):
    """
    Template for DNS Proxy Opcode feature

    author: Anil Rao
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.loopbackint0 = self.drive_data['loopbacks'][0]
        self.loopbackipmask0 = self.drive_data['loopbacks'][1]
        self.loopbackip0 = self.loopbackipmask0.split("/")[0]
        self.loopbackmask0 = int(self.loopbackipmask0.split("/")[1])
        self.loopbackzone0 = self.drive_data['loopbacks'][2]
        self.loopbackvrf0 = self.drive_data['loopbacks'][3]
        self.loopbackint1 = self.drive_data['loopback1'][0]
        self.loopbackipmask1 = self.drive_data['loopback1'][1]
        self.loopbackip1 = self.loopbackipmask1.split("/")[0]
        self.loopbackmask1 = int(self.loopbackipmask1.split("/")[1])
        self.loopbackzone1 = self.drive_data['loopback1'][2]
        self.loopbackvrf1 = self.drive_data['loopback1'][3]
        self.loopbackint2 = self.drive_data['loopback2'][0]
        self.loopbackipmask2 = self.drive_data['loopback2'][1]
        self.loopbackip2 = self.loopbackipmask2.split("/")[0]
        self.loopbackmask2 = int(self.loopbackipmask2.split("/")[1])
        self.loopbackzone2 = self.drive_data['loopback2'][2]
        self.loopbackvrf2 = self.drive_data['loopback2'][3]
        self.loopbackint3 = self.drive_data['loopback3'][0]
        self.loopbackipmask3 = self.drive_data['loopback3'][1]
        self.loopbackip3 = self.loopbackipmask3.split("/")[0]
        self.loopbackmask3 = int(self.loopbackipmask3.split("/")[1])
        self.loopbackzone3 = self.drive_data['loopback3'][2]
        self.loopbackvrf3 = self.drive_data['loopback3'][3]
        self.dnsservervrf = self.drive_data['dnsservervrf']
        self.dnsserversA_addr = ",".join(self.drive_data['dnsserversA'])
        self.dnsserversA_addr1 = self.drive_data['dnsserversA'][0]
        self.dnsserversA_addr2 = self.drive_data['dnsserversA'][1]
        self.dnsserversB_addr = ",".join(self.drive_data['dnsserversB'])
        self.dnsserversB_addr1 = self.drive_data['dnsserversB'][0]
        self.dnsserversB_addr2 = self.drive_data['dnsserversB'][1]
        self.dnsserversA_domain = ",".join(self.drive_data['dnsdomainsA'])
        self.dnsserversA_domain1 = self.drive_data['dnsdomainsA'][0]
        self.dnsserversA_domain2 = self.drive_data['dnsdomainsA'][1]
        self.wildcard_domains = ",".join(self.drive_data['wildcarddomainsA'])
        self.wildcard_domain1 = self.drive_data['wildcarddomainsA'][0]
        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.BIO1 = self.drive_data["BIO"][0]
        self.dns_proxy_zones = self.drive_data["dns_proxy_zones"]
        self.HA_appliances = self.drive_data["HA_appliances"]
        self.flow_count = 1
        self.flow_index = 0
        self.ports = ['53']
        self.wan_fw = {"wan0": "0"}
        self.intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
        self.error = "server can't find"
        self.step.genStep("Testcase specific initialization started")
        self.traffic_src = self.drive_data['traffic_src']
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        self.dst_ip_localdns = self.drive_data['dnsserversA']
        self.dst_ip_globaldns = self.drive_data['dnsserversB']
        self.localdns = self.drive_data['dnsdomainsA']
        self.step.genStep("Completed Initial setup")

    def configure_logging_level(self, sps=None, log_level="info"):
        """
        This method is used to configure logging level
        :param sps: list of sps
        :param log_level: logging level eg. info/debug
        :return:
        """
        self.step.genStep("Configure logging level to {}".format(log_level))
        if sps is None:
            sps = self.sps
        for sp in sps:
            self.spsession[sp['name']].execute("conf t")
            self.spsession[sp['name']].execute("logging local {}".format(log_level))
            self.spsession[sp['name']].execute("write mem")
            self.spsession[sp['name']].execute("exit")

    def monitor_dns_proxy_opcode(self, sp=None):
        """
        This method is used for configuring monitor DNS proxy logs
        Command: show log continuous matching "DNS proxy"
        :param sps: list of sps
        :return:
        """
        if sp is None:
            sp = self.sp1
        self.spa_session1 = ApplianceSession(sp, ssh_private_key=None)
        self.configure_logging_level(sps=[self.sp1], log_level="debug")
        self.spa_session1.execute("show log continuous matching \"DNS proxy\"")

    def start_capture_logs(self, sp=None, output="output.txt"):
        """
        This method is used to start capturing logs specified in input arg
        :param sps: list of sps
        :param output: output file where the logs are going to be captured
        :return:
        """
        self.step.genStep("Enter the shell prompt and start capturing the logs from /var/log/messages")
        if sp is None:
            sp = self.sp1
        self.spa_session2 = ApplianceSession(sp, ssh_private_key=None)
        self.configure_logging_level(sps=[self.sp1], log_level="debug")
        applianceCliToShell(self.spa_session2)
        self.spa_session2.execute("rm -rf {}".format(output))
        self.spa_session2.execute("tail -f /var/log/messages | grep \"DNS proxy\" | tee {} &".format(output))

    def validate_captured_logs(self, output="output.txt", input=""):
        """
        This method is used to validate the DNS proxy opcode logs in output.txt file captured
        :param sps: list of sps
        :param output: output file where the logs are captured
        :param input: DNS proxy log print to be verified in output.txt
                eg. [tunneld.DEBUG]: DNS proxy : qr:0, opcode:0 - Std DNS query; continue processing
        :return:
        """
        self.step.genStep("Stop the capture by killall tail")
        self.spa_session2.execute("killall tail")
        output_log = self.spa_session2.execute('cat {}'.format(output))
        self.step.genStep("Check that DNS proxy opcode log captured in {} file".format(output))
        self.step.genStep("output_log: {}".format(output_log))
        self.step.genInfo("DNS proxy log to be verified: {}".format(input))
        assert_true(input in output_log, "DNS proxy Opcode verification failed")

    def del_route_policy(self, sp=None, map=None, priority=None):
        """
        This method is used to delete route policy with map1 and priority 10
        :param map: map name of route policy eg: map1
        :param priority: priority of route policy eg. 10
        :return:
        """
        if sp is None:
            sp = self.sp1
        if map is None:
            map = "map1"
        if priority is None:
            priority = "10"
        self.spsession[sp['name']].execute("conf t")
        self.spsession[sp['name']].execute("no route-map {} {}".format(map, priority))
        self.spsession[sp['name']].execute("write mem")
        self.spsession[sp['name']].execute("exit")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows(sps=[self.sp1])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.spa_session1.close()
            self.spa_session2.execute("killall tail")
            self.spa_session2.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)