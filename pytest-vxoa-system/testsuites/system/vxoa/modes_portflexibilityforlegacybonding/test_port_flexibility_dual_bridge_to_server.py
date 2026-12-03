import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityDualBridgeToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityDualBridgeToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3226:Change from Dual Bridge to Server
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

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual bridge.")
        ip1 = self.tgs[0]['app_ip']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para['SP11_APPIP']
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s" % (ip1, nh1, ip2, nh2))
        self.spsessions[0].execute("write memory")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip1 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip1 in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (bvi1)'])
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        # Because of bug 32052, following steps were added.
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False

    def test_PortFlexibilityDualBridgeToServer(self):
        self.systemVxoaPortFlexibilityTemp()
