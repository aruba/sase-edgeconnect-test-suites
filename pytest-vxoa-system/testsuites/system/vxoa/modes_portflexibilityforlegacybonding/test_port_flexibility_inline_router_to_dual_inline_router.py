import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityInlineRouterToDualInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityInlineRouterToDualInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3236:Change from Inline Router to Dual Inline Router
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs_info[3]['app_ip'], self.tgs[1]['app_ip']], [self.tgs_info[5]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs_info[3]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tgs_info[5]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.verify_ip_table = True
        self.reboot_required = False
    
    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - inline-router.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from inline router to dual inline-router mode.")
        list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityInlineRouterToDualInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
