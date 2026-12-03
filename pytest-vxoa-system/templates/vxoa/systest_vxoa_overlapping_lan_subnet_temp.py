import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


class SystemVxoaOverlappingLanSubnetTemp(FlowsHelpers, TestCase):
    """
    Steps of this template:
    1. Configure two static routes with different metric for tgc
    2. Send traffic from ecvc to tgc
    3. Verify flow via lan0
    4. Send traffic from tgb to tgc
    5. Verify flow via lan0
    6. Admin down interface lan0
    7. Admin up interface lan0

    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tgs_info = createSpecificTgInfos(['tgb', 'tgc'])
        self.tgb = self.tgs_info[0]  # Traffic Client B
        self.tgc = self.tgs_info[1]  # Traffic Server C
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps_name = ['ecvb', 'ecvc']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.fCli = FlowsCli()
        self.sub = (lab_credentials.get('ip_1359') + "/24")
        self.init()
        self.__enableSubnetSharingAndAddLocal()

    def systemVxoaOverlappingLanSubnetTemp(self):
        self.configStaticRoute()
        self.configIpRoute()

        self.verifyFlowByTcpDump('lan0', self.tb_para['SP6_APPIP'])

        self.createTunnel()
        self.sendIperfTraffic()
        self.verifyFlow('lan0')

    def systemVxoaOverlappingLanSubnetAdminDownTemp(self):
        self.configStaticRoute()
        self.configIpRoute()
        self.createTunnel()

        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=True)
        self.verifyFlowByTcpDump('lan1', self.tb_para['SP7_APPIP'])

        self.sendIperfTraffic()
        self.verifyFlow('lan1')
        self.__abortSendTrafficsByIperf()

        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=False)
        self.configIpRouteForLan0()
        #self.verifyFlowByTcpDump('lan0', self.tb_para['SP6_APPIP'])

        self.sendIperfTraffic()
        self.verifyFlow('lan0')

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b', 'c']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def configStaticRoute(self):
        self.step.genStep("Configure static route.")
        self.spsessions[1].execute("subnet %s nexthop %s interface lan0" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "subnet %s nexthop %s interface lan0 advertize enable" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "subnet %s nexthop %s interface lan0 metric 50" % (self.sub, self.tb_para['VR1-eth0']))

        self.spsessions[1].execute("subnet %s nexthop %s interface lan1" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "subnet %s nexthop %s interface lan1" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "subnet %s nexthop %s interface lan1 advertize enable" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "subnet %s nexthop %s interface lan1 metric 60" % (self.sub, self.tb_para['VR1-eth0']))

        time.sleep(5)

    def configIpRoute(self):
        self.step.genStep("Configure ip route table.")
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("ip route add %s via %s dev lan0 metric 50" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute("ip route add %s via %s dev lan1 metric 60" % (self.sub, self.tb_para['VR1-eth0']))
        time.sleep(5)
        applianceShellToCli(self.spsessions[1])

    def configIpRouteForLan0(self):
        self.step.genStep("Configure ip route table for lan0.")
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("ip route add %s via %s dev lan0 metric 50" % (self.sub, self.tb_para['VR1-eth0']))
        time.sleep(5)
        applianceShellToCli(self.spsessions[1])

    def createTunnel(self):
        self.step.genStep("Create a tunnel between appliance ecvb and ecvc")
        tunnel_a = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
        tunnel_b = "%s_to_%s" % (self.sps[1]['name'], self.sps[0]['name'])
        self.spsessions[0].execute(
            "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_a, self.tb_para['SP4_APPIP'], self.tb_para['SP5_APPIP']))
        self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
        self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
        self.spsessions[1].execute(
            "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_b, self.tb_para['SP5_APPIP'], self.tb_para['SP4_APPIP']))
        self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
        self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)
        assert_true(self.verifyTunnelUp(tunnel_a))

    def adminDownInterface(self, nexthop, down=True):
        self.step.genStep("Admin down interface with IP %s: %s." % (nexthop, down))
        action = "" if down else "no"
        cmd = "%s interface lan0 shutdown" % action
        self.step.genInfo(self.spsessions[1].execute(cmd))
        response = self.spsessions[1].execute('show interfaces lan0')
        exp_status = re.findall(r'Admin up:.*', response)[0].split()[2]
        if down:
            assert_equal(exp_status, 'no')
        else:
            assert_equal(exp_status, 'yes')

    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def sendIperfTraffic(self):
        self.clearFlows()
        self.step.genStep("Send iperf traffic from tg.")
        self.tgc['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        time.sleep(10)
        self.tgb['tgsess'].execute('nohup iperf3 -c  %s -t 600 -b 4.000000M -l 8K -u -p 2481 &' % self.tb_para['TG7_DPIP'])
        time.sleep(10)

    def __abortSendTrafficsByIperf(self):
        self.step.genStep("Stop Iperf traffic")
        self.tgb['tgsess'].execute("killall -9 iperf3")
        self.tgc['tgsess'].execute("killall -9 iperf3")
        time.sleep(3)

    def sendPingTraffic(self):
        self.step.genStep("Send ping traffic from appliance.")
        self.spsessions[1].execute('nohup ping %s &' % self.tb_para['TG7_DPIP'])
        time.sleep(10)

    def __abortSendTrafficsByPing(self):
        self.step.genStep("Stop Ping traffic")
        self.spsessions[1].execute("killall -9 ping")
        applianceShellToCli(self.spsessions[1])

    def verifyFlowByTcpDump(self, interface, src_ip):
        self.step.genStep("Verify flow via %s by tcpdump" % interface)
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("tcpdump -i %s > /tmp/p1.pcap &" % interface)

        self.sendPingTraffic()
        time.sleep(60)

        output1 = self.spsessions[1].execute("cat /tmp/p1.pcap | grep '%s > %s'" % (src_ip, self.tb_para['TG7_DPIP']))
        output2 = self.spsessions[1].execute("cat /tmp/p1.pcap | grep '%s > %s'" % (self.tb_para['TG7_DPIP'], src_ip))
        self.step.genInfo(output1)
        self.step.genInfo(output2)
        self.step.genInfo('p1.pcap output.')
        assert_false(len(output1) == 0)
        assert_false(len(output2) == 0)

        self.spsessions[1].execute("killall tcpdump")
        self.__abortSendTrafficsByPing()

    def verifyFlow(self, exp_interface):
        details = \
            self.getFlowDetailRest(self.tb_para['TG4_DPIP'], self.tb_para['TG7_DPIP'], '2481', self.sps[1])['General']['Route']
        act_interface = re.search(r"(lan\d+|hairpin\d+)", details['LAN routing'].lower()).group(0)
        self.step.genInfo(
            "Verify flow via interface: Actual: %s, Expected: %s." % (act_interface, exp_interface))
        assert_true(
            (act_interface == exp_interface) or ("hairpin" in act_interface),
            f"Actual interface '{act_interface}' does not match expected '{exp_interface}'"
        )

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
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
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route.")
        self.spsessions[1].execute(
            "no subnet %s nexthop %s interface lan0" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute(
            "no subnet %s nexthop %s interface lan1" % (self.sub, self.tb_para['VR1-eth0']))

    def restoreIpRoute(self):
        self.step.genStep("Restore ip route table.")
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("ip route delete %s via %s dev lan0 metric 50" % (self.sub, self.tb_para['VR1-eth0']))
        self.spsessions[1].execute("ip route delete %s via %s dev lan1 metric 60" % (self.sub, self.tb_para['VR1-eth0']))
        time.sleep(5)
        applianceShellToCli(self.spsessions[1])

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            deleteTunnel(self.spsessions)
            self.restoreStaticRoute()
            self.restoreIpRoute()
            self.after()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
