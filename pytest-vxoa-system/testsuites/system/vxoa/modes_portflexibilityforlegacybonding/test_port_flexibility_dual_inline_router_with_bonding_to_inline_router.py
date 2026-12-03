import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualInlineRouterWithBondingToInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualInlineRouterWithBondingToInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3243:Change from Dual Inline Router with Bonding to Inline Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]  + ['system bonding disable']

    def before(self):
        self.spsessions[0].execute('system bonding enable')
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal('yes', sys_info['Bonding Enabled'])
    
    def switchMode(self):
        self.step.genStep("Switch appliance from dual inline router with bonding to inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute('system bonding disable')
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityDualInlineRouterWithBondingToInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
