import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.test_no_tunnel_created_on_lan0,
    pytest.mark.skip()
]
class TestNoTunnelCreatedOnLan0(FlowsHelpers, TestCase):
    """
    The purpose of this test is to verify that a tunnel cannot be created on LAN0.
    author: swu
    Testlink: vxoa-3103
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genStep("Get testbed parameters")
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo("Print testbed parameters %s" % tb_para)
        self.spa_wan0 = tb_para['SP1_APPIP']
        self.spb_wan0 = tb_para['SP2_APPIP']
        self.timeout = self.drive_data['timeout'][0]
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Delete all existing tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        time.sleep(10)
        self.step.genStep("Enable'Automatically establish tunnels'on both appliances")
        self.spsessions[0].execute("system auto-tunnel enable")
        self.spsessions[1].execute("system auto-tunnel enable")
        self.spsessions[0].execute("system auto-ipid enable")
        self.spsessions[1].execute("system auto-ipid enable")
        self.spsessions[0].execute("wr m")
        self.spsessions[1].execute("wr m")
        time.sleep(30)

    def testNoTunnelCreatedOnLan0(self):
        self.step.genStep("Verify auto tunnel enable")
        auto_tunnel_enable = False
        for i in range(10):
            if getSystemInfo(self.spsessions[0])['Auto Tunnel Enabled'] == 'yes' and getSystemInfo(self.spsessions[0])['Auto Tunnel Enabled'] == 'yes':
                auto_tunnel_enable = True
                break
            else:
                self.spsessions[0].execute("system auto-tunnel enable")
                self.spsessions[1].execute("system auto-tunnel enable")
                self.spsessions[0].execute("wr m")
                self.spsessions[1].execute("wr m")
                time.sleep(10)
        self.step.genInfo("Auto Tunnel Enabled: %s" % auto_tunnel_enable)
        assert_true(auto_tunnel_enable)
        self.__configSubnetSharing('enable')

        self.step.genStep("Send traffics to triger creating tunnel")
        self.__generateTraffics()

        self.step.genInfo("Wait a minute to get tunnel initialized")
        time.sleep(int(self.timeout))

        self.__stopTraffics()
        self.step.genStep("Get appliance tunnel info")
        self.verifyTunnelsUpCount(self.spsessions, 1)
        tunnel = getTunnelInfo(self.spsessions[0])
        self.step.genInfo("Print tunnel info %s" % tunnel)
        expect_tunnel = "auto_tun_" + self.spa_wan0 + "_to_" + self.spb_wan0
        self.step.genInfo("Print tunnel name is: %s,  expected tunnel is: %s" % (tunnel["name"], expect_tunnel))
        assert_equal(tunnel["name"], expect_tunnel)
        assert_equal(self.spa_wan0, tunnel['Local IP address'])
        assert_equal(self.spb_wan0, tunnel['Remote IP address'])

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

    def tearDown(self):
        try:
            self.step.genStep("Restore the 'Automatically establish tunnels' to default disable")
            self.spsessions[0].execute("system auto-tunnel disable")
            self.spsessions[1].execute("system auto-tunnel disable")
            self.spsessions[0].execute("system auto-ipid disable")
            self.spsessions[1].execute("system auto-ipid disable")
            self.__stopTraffics()
            clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)
            self.spsessions[0].execute('write memory')
            self.spsessions[0].close()
            self.spsessions[1].execute('write memory')
            self.spsessions[1].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)