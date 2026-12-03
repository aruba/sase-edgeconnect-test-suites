import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityInlineRouterToDualInlineRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityInlineRouterToDualInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3244:Change from Inline Router to Dual Inline Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True
        self.verify_ip_table = True
        
    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ['system bonding disable']
    
    def before(self):
        self.step.genStep("Pre-setup: switch to original mode - inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Inline Router to Dual Inline Router with Bonding mode.")
        list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityInlineRouterToDualInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
