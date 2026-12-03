import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityBridgeWithSecondaryInterfaceToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeWithSecondaryInterfaceToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3424:Change from Bridge with Secondary Interface to Server
    author: yizhang
    """

    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section

    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.flow_test_required = True
        self.reboot_required = False

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - bridge with secondary interface.")
        ip = self.tgs[0]['app_ip']
        ip_sec = "%s%s" % (re.findall(r'.*\.', ip)[0], int(re.findall(r'\d+$', ip)[0]) + 1)
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("no system mode")
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("write memory")
        self.reboot()
        # too quick to add interface bvi0:1, will prompt "% Unknown interface bvi0"
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (ip_sec, nh))
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(ip_sec in response)

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge with secondary interface to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        # Because of bug 32052, following steps were added.
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibilityBridgeWithSecondaryInterfaceToServer(self):
        self.systemVxoaPortFlexibilityTemp()
