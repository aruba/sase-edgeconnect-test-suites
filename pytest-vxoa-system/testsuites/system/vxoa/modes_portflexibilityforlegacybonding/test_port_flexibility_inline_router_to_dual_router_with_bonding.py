import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityInlineRouterToDualRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityInlineRouterToDualRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3238:Change from Inline Router to Dual Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True
        
    def getOrigModeConfig(self):
        return ['no system router rtr1', 'no system router rtr2'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ['system bonding disable']
    
    def before(self):
        self.step.genStep("Pre-setup: switch to original mode - inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Inline Router to Dual Router with Bonding mode.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s" % (self.tb_para['SP4_APPIP'], self.tb_para['WANEM_DPIP6'], self.tb_para['SP6_APPIP'], self.tb_para['WANEM_DPIP7']))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityInlineRouterToDualRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
