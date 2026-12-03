import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_auto_opt,
    pytest.mark.test_subnet_sharing_enable,
    pytest.mark.skip()
]
class TestAutoOptSubnetSharing(TestCase):
    """
    Test traffic is optimized when subnet sharing enabled and not optimized when disabled.
    author: swu
    Testlink: vxoa-2959
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.subnetcli = SubnetCli()
        self.flowscli = FlowsCli()
        self.tunnelscli = TunnelsCli()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genStep("Get testbed parameters")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.timeout = self.drive_data['timeout'][0]
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep("Enable'Automatically establish tunnels'on both appliances")
        self.spsessions[0].execute("system auto-tunnel enable")
        self.spsessions[1].execute("system auto-tunnel enable")
        self.spsessions[0].execute("system auto-ipid enable")
        self.spsessions[1].execute("system auto-ipid enable")
        self.spsessions[0].execute("system auto-syn enable")
        self.spsessions[1].execute("system auto-syn enable")

        self.step.genStep("Set the default route-map with auto-opt")
        self.spsessions[0].execute("route-map map1 65535 set auto-optimize if-down pass-through")
        self.spsessions[1].execute("route-map map1 65535 set auto-optimize if-down pass-through")

        self.step.genStep("Enable subnet sharing")
        self.spsessions[0].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan  enable")
        time.sleep(5)
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")

    def __verifyTunnel(self, spsession, expect_tunnel, local_ip, remote_ip):
        self.tunnelscli.verifyTunnelsUpCount(spsession, 1)
        tunnel = getTunnelInfo(spsession)
        self.step.genInfo("Print tunnel info %s" % tunnel)

        self.step.genStep("Verify expected tunnel is created")
        self.step.genInfo("Print actual tunnel name is: %s,  expected tunnel is: %s" % (tunnel["name"], expect_tunnel))
        assert_equal(tunnel["name"], expect_tunnel)
        assert_equal(local_ip, tunnel['Local IP address'])
        assert_equal(remote_ip, tunnel['Remote IP address'])

    def __verifyFlows(self, spsession, expect_flow, expect_tunnel):
        self.step.genStep("Get flows data from cli")
        assert_true(self.flowscli.verifyFlowsCount(spsession, 3, ports=['0','5001','5002'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        flows = self.flowscli.getFlows(spsession, ports=['0', '5001', '5002'])

        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['tunnel']).lower() == str(expect_tunnel).lower()]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            port = None
            if int(item["port1"]) < int(item["port2"]):
                port = item["port1"]
            else:
                port = item["port2"]
            actual_flow.append([min, port, max, item["protocol"], item["tunnel"]])

        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_equal(actual_flow, expect_flow)

    def __checkTcpFlows(self, spsession, expect_tunnel):
        """
        Check if tcp traffic is sent over expect_tunnel
        :param spsession: appliance session
        :param expect_tunnel:
        :return: True is tcp traffic is sent over expect_tunnel, else False
        """
        self.step.genStep("Get flows data from cli")
        assert_true(self.flowscli.verifyFlowsCount(spsession, 3, ports=['5001', '0', '5002'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        flows = self.flowscli.getFlows(spsession, ports=['5001', '5002'])

        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['tunnel']).lower() == str(expect_tunnel).lower()]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            port = None
            if int(item["port1"]) < int(item["port2"]):
                port = item["port1"]
            else:
                port = item["port2"]
            actual_flow.append([min, port, max, item["protocol"], item["tunnel"]])
            if item["port2"] == "5001" and item["protocol"]== "tcp" and item["tunnel"] == expect_tunnel:
                return True
            else:
                continue

        return False

    def __generateTraffics(self):
        self.step.genStep("Send tcp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['5001'], protocol='tcp', duration=10000)
        self.step.genStep("Send icmp traffic between tgs")
        pinging(self.tgs[0], self.tgs[1], params='-I eth1')
        self.step.genStep("Send udp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['5002'], protocol='udp', duration=10000)
        time.sleep(int(self.timeout))

    def __stopTraffics(self):
        self.step.genStep("Stop traffics")
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        pingAbort(self.tgs[0])
        time.sleep(5)
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')

    def test_AutoOptSubnetSharing(self):
        assert_true(self.subnetcli.verifySubnetSharingEnabled(self.spsessions[0]) == True, "Subnet sharing is not enabled")
        assert_true(self.subnetcli.verifySubnetSharingEnabled(self.spsessions[1]) == True, "Subnet sharing is not enabled")

        self.step.genStep("Delete all existing tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("Send traffic between tgs to triger creating tunnel")
        self.__generateTraffics()

        self.step.genStep("Wait %s seconds to make tunnel get initialized" % self.timeout)
        time.sleep(int(self.timeout))

        self.__stopTraffics()
        time.sleep(2)

        self.step.genStep("Verify automatically created tunnel on each appliance")
        expect_tunnel_sp1 = "auto_tun_" + self.spa_wan0 + "_to_" + self.spb_wan0
        self.step.genStep("Exp tunnel on spa: %s" % expect_tunnel_sp1)
        self.__verifyTunnel(self.spsessions[0], expect_tunnel_sp1, self.spa_wan0, self.spb_wan0)
        expect_tunnel_sp2 = "auto_tun_" + self.spb_wan0 + "_to_" + self.spa_wan0
        self.step.genStep("Exp tunnel on spb: %s" % expect_tunnel_sp2)
        self.__verifyTunnel(self.spsessions[1], expect_tunnel_sp2, self.spb_wan0, self.spa_wan0)

        self.__generateTraffics()

        for i in range(3):
            if self.__checkTcpFlows(self.spsessions[0], expect_tunnel_sp1) == True:
                break
            else:
                self.__stopTraffics()
                time.sleep(int(self.timeout))
                self.__generateTraffics()

        self.step.genStep("Verify flows")
        max = (self.tgs[0]['datapath_ip'] > self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        min = (self.tgs[0]['datapath_ip'] < self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])

        expect_flow = [[min, '5001', max, 'tcp', expect_tunnel_sp1],\
                       [min, '0', max, 'icmp', expect_tunnel_sp1],\
                       [min, '5002', max, 'udp', expect_tunnel_sp1]]
        self.__verifyFlows(self.spsessions[0], expect_flow, expect_tunnel_sp1)

        self.__stopTraffics()

        self.step.genStep("Delete all existing tunnels")
        deleteTunnel(self.spsessions)

        # self.tunnelscli.verifyTunnelsUpCount(self.spsessions, 0)

        self.step.genStep("Disable subnet sharing")
        self.spsessions[0].execute("system auto-subnet add-local disable")
        self.spsessions[1].execute("system auto-subnet add-local disable")

        self.step.genStep("Disable'Automatically establish tunnels'on both appliances")
        self.spsessions[0].execute("system auto-tunnel disable")
        self.spsessions[1].execute("system auto-tunnel disable")

        self.__generateTraffics()

        self.step.genStep("Verify flows")
        max = (self.tgs[0]['datapath_ip'] > self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        min = (self.tgs[0]['datapath_ip'] < self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])

        expect_flow = [[min, '5001', max, 'tcp', "pass-through"],\
                       [min, '0', max, 'icmp', "pass-through"],\
                       [min, '5002', max, 'udp', "pass-through"]]
        self.__verifyFlows(self.spsessions[0], expect_flow, "pass-through")

    def tearDown(self):
        try:
            self.__stopTraffics()

            self.step.genStep("Disable'Automatically establish tunnels'on both appliances")
            self.spsessions[0].execute("system auto-tunnel disable")
            self.spsessions[1].execute("system auto-tunnel disable")

            # self.step.genStep("Restore subnet sharing to default")
            # self.spsessions[0].execute("system auto-subnet enable")
            # self.spsessions[0].execute("system auto-subnet add-local-lan disable")
            # self.spsessions[0].execute("system auto-subnet add-local-wan disable")
            #
            # self.spsessions[1].execute("system auto-subnet enable")
            # self.spsessions[1].execute("system auto-subnet add-local-lan disable")
            # self.spsessions[1].execute("system auto-subnet add-local-wan disable")

            self.step.genStep("Restore tunnel")
            resetTunnel(self.spsessions, self.sps)

            clearAllTgInfos(self.tgs)

            self.step.genStep("Close sp sessions")
            self.spsessions[0].execute('write memory')
            self.spsessions[0].close()
            self.spsessions[1].execute('write memory')
            self.spsessions[1].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            [[(lab_credentials.get('ip_0843')), '0', (lab_credentials.get('ip_0844')), 'icmp', 'pass-through-unshaped'],
             [(lab_credentials.get('ip_0847')), '0', (lab_credentials.get('ip_0851')), 'icmp', 'pass-through-unshaped'],
             [(lab_credentials.get('ip_0847')), '50001', (lab_credentials.get('ip_0851')), 'tcp', 'pass-through-unshaped'],
             [(lab_credentials.get('ip_0847')), '50002', (lab_credentials.get('ip_0851')), 'udp', 'pass-through-unshaped'],
             [(lab_credentials.get('ip_0849')), '0', (lab_credentials.get('ip_0850')), 'icmp', 'pass-through-unshaped']] != [
                [(lab_credentials.get('ip_0847')), '0', (lab_credentials.get('ip_0851')), 'icmp', 'pass-through-unshaped'],
                [(lab_credentials.get('ip_0847')), '50001', (lab_credentials.get('ip_0851')), 'tcp', 'pass-through-unshaped'],
                [(lab_credentials.get('ip_0847')), '50002', (lab_credentials.get('ip_0851')), 'udp', 'pass-through-unshaped']]
