import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_tunnel_ipsec_gre_udp_pt_up_active_ILRM
]
class TestTunnelIpsecGreUdpPtUpActive(TestCase):
    """
    VXOA-41782: Verify gre/udp/ipsec/passthrough tunnels could be created and up active.
    author: Natasha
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
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_tunnel_ipsec_gre_udp_pt_up_active_ILRM(self):
        self.configOrchTunnels()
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
        self.step.genStep("On spa, create underlay ipsec tunnel %s local ip %s remote ip %s." % (self.tunnel_name, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0']))
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto %s" % (
        self.tunnel_name, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0'], 'gre' if mode == 'ipsec' else mode))
        self.step.genStep("On spb, create underlay ipsec tunnel %s local ip %s remote ip %s." % (self.tunnel_name, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0']))
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto %s" % (
        self.tunnel_name, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0'], 'gre' if mode == 'ipsec' else mode))
        if mode == 'ipsec':
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % self.tunnel_name)
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % self.tunnel_name)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel_name)
        self.spsessions[1].execute("interface tunnel %s admin up" % self.tunnel_name)

    def __createPassthroughTunnel(self):
        self.step.genStep("On spa, create passthrough tunnel %s with local ip %s." % (self.tunnel_name, self.tb_para['ECVA-WAN0']))
        self.spsessions[0].execute("interface tunnel %s create %s 0.0.0.0 32 auto no_encap" % (self.tunnel_name, self.tb_para['ECVA-WAN0']))
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel_name)

    def __verifyTunnelUp(self, tunnel):
        for i in range(24):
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
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configOrchTunnels(self):
        self.step.genStep("Create a passthrough tunnel that is exepected to be created when the appliances are discovered by Orch")
        interface = ["LAN0", "WAN0"]
        for i, session in enumerate(self.spsessions):
            if "ECVA" in self.spsessions[i].hostname:
                appliance = "ECVA"
            else:
                appliance = "ECVB"
            for j, intf in enumerate(interface, start=1):
                cmd = [f'interface tunnel passThrough_{j} create {self.tb_para[f"{appliance}-{intf}"]} 0.0.0.0 100 auto no_encap',
                   f'interface tunnel passThrough_{j} admin up',
                   f'interface tunnel passThrough_{j} alias Passthrough_{intf.lower()}',
                   f'interface tunnel passThrough_{j} control-packet dscp be',
                   f'interface tunnel passThrough_{j} gms-marked',
                   f'interface tunnel passThrough_{j} gre-protocol 2048',
                   f'interface tunnel passThrough_{j} max-bandwidth 0',
                   f'interface tunnel passThrough_{j} nat-mode none',
                   f'interface tunnel passThrough_{j} packet coalesce enable',
                   f'interface tunnel passThrough_{j} packet coalesce wait 0',
                   f'interface tunnel passThrough_{j} packet fec disable',
                   f'interface tunnel passThrough_{j} packet fec ratio 1:10',
                   f'interface tunnel passThrough_{j} packet reorder wait 100',
                   f'interface tunnel passThrough_{j} peer-name unassigned',
                   f'interface tunnel passThrough_{j} tag-name {intf.lower()}',
                   f'interface tunnel passThrough_{j} threshold fastfail disable',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait base-ms 150',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait rtt-x 2',
                   f'interface tunnel passThrough_{j} threshold jitter 0',
                   f'interface tunnel passThrough_{j} threshold latency 0',
                   f'interface tunnel passThrough_{j} threshold loss 0.000000',
                   f'interface tunnel passThrough_{j} threshold retry-count 30',
                   f'interface tunnel passThrough_{j} udp-flow 256',
                   f'interface tunnel passThrough_{j} udp-port 4163']
            list([session.execute(x, timeout=60) for x in cmd])
            session.execute("write mem")
        time.sleep(20)
