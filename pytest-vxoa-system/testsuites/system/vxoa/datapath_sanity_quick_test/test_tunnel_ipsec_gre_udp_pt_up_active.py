import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.sanity_quick_test,
    pytest.mark.test_tunnel_ipsec_gre_udp_pt_up_active
]
class TestTunnelIpsecGreUdpPtUpActive(TestCase):
    """
    VXOA-41782: Verify gre/udp/ipsec/passthrough tunnels could be created and up active.
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.modes = ['gre', 'udp', 'ipsec', 'pt']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genStep("Setup: Delete all tunnels.")
        deleteTunnel(self.spsessions)

    def test_tunnel_ipsec_gre_udp_pt_up_active(self):
        for mode in self.modes:
            self.tunnel_name = "tunnel_%s" % mode
            self.step.genStep("Create tunnel %s." % self.tunnel_name)
            if mode == 'pt':
                self.__createPassthroughTunnel()
            else:
                self.__createUnderlayTunnel(mode)

            self.step.genStep("Verify tunnel %s is up and active." % self.tunnel_name)
            assert_true(self.__verifyTunnelUp(self.tunnel_name), "Tunnel doesn't become up in 1 min.")

            self.step.genStep("Verify tunnel mode is %s." % mode)
            mode, ipsec = ('gre', 'yes') if mode == 'ipsec' else (mode, 'no')
            mode = 'no_encap' if mode == 'pt' else mode
            self.__verifyTunnelmode(self.tunnel_name, mode, ipsec)

            self.step.genStep("Delete tunnel.")
            deleteTunnel(self.spsessions)
    
    def __createUnderlayTunnel(self, mode):
        self.step.genStep("On spa, create underlay ipsec tunnel %s local ip %s remote ip %s." % (self.tunnel_name, self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']))
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto %s" % (
        self.tunnel_name, self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP'], 'gre' if mode == 'ipsec' else mode))
        self.step.genStep("On spb, create underlay ipsec tunnel %s local ip %s remote ip %s." % (self.tunnel_name, self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']))
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto %s" % (
        self.tunnel_name, self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP'], 'gre' if mode == 'ipsec' else mode))
        if mode == 'ipsec':
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % self.tunnel_name)
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % self.tunnel_name)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel_name)
        self.spsessions[1].execute("interface tunnel %s admin up" % self.tunnel_name)

    def __createPassthroughTunnel(self):
        self.step.genStep("On spa, create passthrough tunnel %s with local ip %s." % (self.tunnel_name, self.tb_para['SP1_APPIP']))
        self.spsessions[0].execute("interface tunnel %s create %s 0.0.0.0 32 auto no_encap" % (self.tunnel_name, self.tb_para['SP1_APPIP']))
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel_name)

    def __verifyTunnelUp(self, tunnel):
        for i in range(6):
            response = self.spsessions[0].execute("show interfaces tunnel %s summary" % tunnel)
            if "Up - Active" in response:
                return True
            else:
                time.sleep(10)
        return False

    def __verifyTunnelmode(self, tunnel, mode, ipsec):
        self.step.genStep("Get tunnel mode.")
        response = self.spsessions[0].execute("show interfaces tunnel %s configured" % tunnel)
        act_mode = re.findall(r'Mode:\s+(\w+)', response)[0]
        act_ipsec_enabled = re.findall(r'IPSec Enabled:\s+(\S+)', response)[0]
        self.step.genInfo("Tunnel mode is %s, exp: %s." % (act_mode, mode))
        self.step.genInfo("Ipsec enabled: %s, exp: %s." % (act_ipsec_enabled, ipsec))
        assert_true(mode in act_mode, "Mode should be %s, but actually it's %s." % (mode, act_mode))
        assert_equal(act_ipsec_enabled, ipsec, "IPSec should be %s." % ("enabled" if ipsec else "disabled"))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete all tunnels and create the default one.")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
