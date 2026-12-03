import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityBridgeToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3224:Change from Bridge to Server.
    author: jhuang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge.")
        ip = self.wanIPs[0][0]
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("system mode server inbound-max-bw 0")
        self.spsessions[0].execute("system mode server outbound-max-bw 4000")
        self.spsessions[0].execute("write memory")
        # Because of bug 32052, following steps were added.
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibilityBridgeToServer(self):
        self.systemVxoaPortFlexibilityTemp()
