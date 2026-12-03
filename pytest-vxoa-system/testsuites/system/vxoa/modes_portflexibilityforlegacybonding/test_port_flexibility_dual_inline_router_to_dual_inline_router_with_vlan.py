import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualInlineRouterToDualInlineRouterWithVlan,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualInlineRouterToDualInlineRouterWithVlan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3247:Change from Dual Inline Router to Dual Inline Router with VLAN
    author: ytan
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs_info[3]['app_ip'], self.tgs[1]['app_ip']],[self.tgs_info[5]['app_ip'], self.tgs[1]['app_ip']], [self.tb_para['SP4_VLANIP'], self.tgs[1]['app_ip']], [self.tb_para['SP6_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs_info[3]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tgs_info[5]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.verify_ip_table = True
        self.reboot_required = False
    
    def getOrigModeConfig(self):
        return ["no system router rtr2"] + ["no system router rtr4"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from dual inline router to Dual inline-router mode with VLAN.")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s"%(self.tb_para['SP4_VLANIP'], self.__getNextHop(self.tb_para['SP4_VLANIP']), self.tb_para['SP4_VLANID']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['SP4_VLANIP'])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.tb_para['SP4_VLANIP'])
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan %s"%(self.tb_para['SP6_VLANIP'], self.__getNextHop(self.tb_para['SP6_VLANIP']), self.tb_para['SP6_VLANID']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.tb_para['SP6_VLANIP'])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.tb_para['SP6_VLANIP'])
        self.spsessions[0].execute("write memory")

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"
    
    def test_PortFlexibilityDualInlineRouterToDualInlineRouterWithVlan(self):
        self.systemVxoaPortFlexibilityTemp()
