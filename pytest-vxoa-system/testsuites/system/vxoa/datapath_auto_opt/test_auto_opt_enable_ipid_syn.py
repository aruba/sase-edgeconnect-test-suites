import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_auto_opt,
    pytest.mark.test_enable_ipid_syn,
    pytest.mark.skip()
]
class TestAutoOptEnableIpidSyn(TestCase):
    """
    Test traffic is optimized when auto-ipid and auto-syn are enabled.
    author: swu
    Testlink: vxoa-2960
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.systemcli = SystemCli()
        self.flowscli = FlowsCli()
        self.tunnelscli = TunnelsCli()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genStep("Get testbed parameters")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo("Print testbed parameters %s" % self.tb_para)
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.timeout = self.drive_data['timeout'][0]
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Delete all existing tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep("Set the default route-map with auto-opt")
        self.spsessions[0].execute("route-map map1 65535 set auto-optimize if-down pass-through")
        self.spsessions[1].execute("route-map map1 65535 set auto-optimize if-down pass-through")

        self.step.genStep("Enable'Automatically establish tunnels'on both appliances")
        self.spsessions[0].execute("system auto-tunnel enable")
        self.spsessions[1].execute("system auto-tunnel enable")

        # enable subnet sharing
        self.__configSubnetSharing('enable')

        self.step.genInfo("Get system auto-ipid and auto-syn settings")
        self.auto_ipid_sp1 = self.systemcli.getAutoIpid(self.spsessions[0])
        self.auto_syn_sp1 = self.systemcli.getAutoSyn(self.spsessions[0])
        self.auto_ipid_sp2 = self.systemcli.getAutoIpid(self.spsessions[1])
        self.auto_syn_sp2 = self.systemcli.getAutoSyn(self.spsessions[1])

        self.step.genStep("Enable system auto-ipid and auto-syn")
        self.systemcli.setIPIDandSyn(self.spsessions[0], ipid="enable", syn="enable")
        self.systemcli.setIPIDandSyn(self.spsessions[1], ipid="enable", syn="enable")
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def __generateTraffics(self):
        self.step.genStep("Send tcp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['5001'], protocol='tcp', duration=10000)
        self.step.genStep("Send icmp traffic between tgs")
        pinging(self.tgs[0], self.tgs[1], params='-I eth1')
        time.sleep(int(self.timeout))

    def __stopTraffics(self):
        self.step.genStep("Stop traffics")
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        pingAbort(self.tgs[0])
        time.sleep(5)

    def __verifyFlows(self, spsession, expect_flow, expect_tunnel):
        self.step.genStep("Get flows data from cli")
        assert_true(self.flowscli.verifyFlowsCount(spsession, 2, ports=['0', '5001'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        flows = self.flowscli.getFlows(spsession, ports=['0', '5001'])

        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['tunnel']).lower() == str(expect_tunnel).lower()]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            if "0" in [item["port1"], item["port2"]]:
                actual_flow.append([min, item["port2"], max, item["protocol"], item["tunnel"]])
            else:
                assert_true("5001" in [item["port1"], item["port2"]])
                actual_flow.append([min, "5001", max, item["protocol"], item["tunnel"]])
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_true(assertRecordsEqual(actual_flow, expect_flow))

    def __verifyTunnel(self, spsession, expect_tunnel, local_ip, remote_ip):
        self.tunnelscli.verifyTunnelsUpCount(spsession, 1)
        tunnel = getTunnelInfo(spsession)
        self.step.genInfo("Print tunnel info %s" % tunnel)

        self.step.genStep("Verify expected tunnel is created")
        self.step.genInfo("Print actual tunnel name is: %s,  expected tunnel is: %s" % (tunnel["name"], expect_tunnel))
        assert_equal(tunnel["name"], expect_tunnel)
        assert_equal(local_ip, tunnel['Local IP address'])
        assert_equal(remote_ip, tunnel['Remote IP address'])

    def __checkTcpFlows(self, spsession, expect_tunnel):
        """
        Check if tcp traffic is sent over expect_tunnel
        :param spsession: appliance session
        :param expect_tunnel:
        :return: True is tcp traffic is sent over expect_tunnel, else False
        """
        self.step.genStep("Get flows data from cli")
        assert_true(self.flowscli.verifyFlowsCount(spsession, 2, ports=['5001', '0'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        assert_true(self.flowscli.verifyFlowsCount(spsession, 2, ports=['5001', '0'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        flows = self.flowscli.getFlows(spsession, ports=['5001', '0'])

        self.step.genInfo("Check tcp flows")
        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['tunnel']).lower() == str(expect_tunnel).lower()]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            actual_flow.append([min, item["port2"], max, item["protocol"], item["tunnel"]])
            if item["port2"] == "5001" and item["protocol"]== "tcp" and item["tunnel"] == expect_tunnel:
                return True
            else:
                continue

        return False

    def test_AutoOptEnableIPIDandSyn(self):
        # make sure the auto-ipid and auto-syn enabled on both appliances
        sp1_ipid_syn_enabled = self.systemcli.checkIPIDandSynEnabled(self.spsessions[0])
        sp2_ipid_syn_enabled = self.systemcli.checkIPIDandSynEnabled(self.spsessions[1])
        assert_true(sp1_ipid_syn_enabled == True)
        assert_true(sp2_ipid_syn_enabled == True)

        max = (self.tgs[0]['datapath_ip'] > self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        min = (self.tgs[0]['datapath_ip'] < self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])

        self.step.genStep("Send traffics to triger creating tunnel")
        self.__generateTraffics()

        self.step.genInfo("Wait a minute to get tunnel initialized")
        time.sleep(int(self.timeout))

        self.__stopTraffics()

        # make sure the tunnels created automatically on both appliances
        self.step.genInfo("Verify automatically created tunnel on each appliance")
        expect_tunnel_sp1 = "auto_tun_" + self.spa_wan0 + "_to_" + self.spb_wan0
        self.__verifyTunnel(self.spsessions[0], expect_tunnel_sp1, self.spa_wan0, self.spb_wan0)
        expect_tunnel_sp2 = "auto_tun_" + self.spb_wan0 + "_to_" + self.spa_wan0
        self.__verifyTunnel(self.spsessions[1], expect_tunnel_sp2, self.spb_wan0, self.spa_wan0)

        self.__generateTraffics()
        # repeat sending traffic until tcp traffic sent over the tunnel
        for i in range(3):
            if self.__checkTcpFlows(self.spsessions[0], expect_tunnel_sp1) == True:
                break
            else:
                self.__stopTraffics()
                time.sleep(int(self.timeout))
                self.__generateTraffics()

        # verify expected flows(traffic sent over tunnel)
        self.step.genStep("Verify flows")
        expect_flow = [[min, '5001', max, 'tcp', expect_tunnel_sp1],\
                       [min, '0', max, 'icmp', expect_tunnel_sp1]]
        self.__verifyFlows(self.spsessions[0], expect_flow, expect_tunnel_sp1)

        self.__stopTraffics()

        self.step.genStep("Bring down the tunnel on both appliances")
        cmd = "interface tunnel " + expect_tunnel_sp1 + " admin down"
        self.spsessions[0].execute(cmd)
        cmd = "interface tunnel " + expect_tunnel_sp2 + " admin down"
        self.spsessions[1].execute(cmd)

        time.sleep(int(self.timeout))

        self.__generateTraffics()

        self.step.genStep("Verify flows when tunnel is down")

        expect_flow = [[min, '5001', max, 'tcp', "pass-through"],\
                       [min, '0', max, 'icmp', "pass-through"]]
        self.__verifyFlows(self.spsessions[0], expect_flow, "pass-through")

        self.step.genStep("Bring up the tunnel again on both appliances")
        cmd = "interface tunnel " + expect_tunnel_sp1 + " admin up"
        self.spsessions[0].execute(cmd)
        cmd = "interface tunnel " + expect_tunnel_sp2 + " admin up"
        self.spsessions[1].execute(cmd)

        time.sleep(int(self.timeout))

        # VXOA-48231, we need to reclassify flow
        self.step.genStep("Reclassify all flows.")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[0])
        time.sleep(30)

        self.step.genStep("Verify flows when tunnel is down")
        expect_flow = [[min, '5001', max, 'tcp', expect_tunnel_sp1],\
                       [min, '0', max, 'icmp', expect_tunnel_sp1]]
        self.__verifyFlows(self.spsessions[0], expect_flow, expect_tunnel_sp1)

    def tearDown(self):
        try:
            self.__stopTraffics()

            self.step.genStep("Disable'Automatically establish tunnels'on both appliances")
            self.spsessions[0].execute("system auto-tunnel disable")
            self.spsessions[1].execute("system auto-tunnel disable")

            self.step.genStep("Restore auto-ipid and auto-syn settings")
            self.systemcli.setIPIDandSyn(self.spsessions[0], self.auto_ipid_sp1, self.auto_syn_sp1)
            self.systemcli.setIPIDandSyn(self.spsessions[1], self.auto_ipid_sp2, self.auto_syn_sp2)

            for num, sess in enumerate(self.spsessions):
                self.step.genStep("Restore 'Automatically include local subnets' to disable as default setting.")
                configLocalSubnetsSharing(sess, status='disable')

            self.step.genStep("Reset tunnel")
            resetTunnel(self.spsessions, self.sps)

            clearAllTgInfos(self.tgs)

            self.step.genStep("Close sp sessions")
            self.spsessions[0].execute('write memory')
            self.spsessions[0].close()
            self.spsessions[1].execute('write memory')
            self.spsessions[1].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)