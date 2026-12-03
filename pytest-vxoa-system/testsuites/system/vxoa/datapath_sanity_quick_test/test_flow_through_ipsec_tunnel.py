import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test,
    pytest.mark.test_flow_through_ipsec_tunnel
]
class TestFlowThroughIpsecTunnel(FlowsHelpers, TestCase):
    """
    VXOA-41855: Verify flow could be transmitted via ipsec tunnel
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genStep("Setup: Create tgs sessions.")
        self.tgs = createAllTgInfos()
        self.step.genStep("Setup: Delete all tunnels.")
        deleteTunnel(self.spsessions)

    def test_flow_through_ipsec_tunnel(self):
        tunnel_name = genRandomChar('alphabet', 8)
        self.step.genStep("On spa, create ipsec tunnel '%s' with local ip: %s, remote ip: %s." % (tunnel_name, self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']))
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_name, self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']))
        self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_name)
        self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_name)
        self.step.genStep("On spb, create ipsec tunnel '%s' with local ip: %s, remote ip: %s." % (tunnel_name, self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']))
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_name, self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']))
        self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_name)
        self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_name)

        self.step.genStep("On spa, add route policy(src ip subnet: %s/32, dst ip subnet: %s/32) to navigate traffic through the ipsec tunnel %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], tunnel_name))
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % tunnel_name)

        self.step.genStep("On spa, verify tunnel %s is up within 10 seconds." % tunnel_name)
        assert_true(self.verifyTunnelUp(tunnel=tunnel_name, loops=2, interval=10), "Tunnel doesn't come up in 10 seconds.")

        self.step.genStep("Send icmp traffic from tga: %s to tgb: %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep("Send tcp traffic(port: 2011) from tga: %s to tgb: %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['2011'], 'tcp')
        self.step.genStep("Send udp traffic(port: 2012) from tga: %s to tgb: %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['2012'], 'udp')

        self.step.genStep("On spa, verify flows are generated and sent through tunnel.")
        self.__verifyFlows('icmp', tunnel_name)
        self.__verifyFlows('tcp', tunnel_name)
        self.__verifyFlows('udp', tunnel_name)

    def __verifyFlows(self, protocol, tunnel):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel == x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Abort icmp, tcp, udp flows.")
            pingAbort(self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.step.genStep("Delete all route policies.")
            deleteRoutePolicies(self.spsessions[0])
            self.step.genStep("Delete and re-built the default tunnel")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
