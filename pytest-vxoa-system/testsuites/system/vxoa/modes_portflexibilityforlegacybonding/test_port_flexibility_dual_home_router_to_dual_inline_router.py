import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToDualInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToDualInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3277:Change from Dual home Router to Dual Inline Router
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],[self.tgs_info[5]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tgs_info[5]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - dual home router.")
        ip1 = self.tb_para["SP4_APPIP"]
        nh1 = self.tb_para["WANEM_DPIP6"]
        ip2 = self.tb_para["SP6_APPIP"]
        nh2 = self.tb_para["WANEM_DPIP7"]
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1, nh1, ip2, nh2))
        self.spsessions[0].execute("write memory")
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'router')
    
    def switchMode(self):
        self.step.genStep("Switch appliance from dual home router to dual inline-router mode.")
        lan0IP = re.findall(r'.*\.', self.tgdpIPs[0][0])[0] + '10'
        lan1IP = re.findall(r'.*\.', self.tgdpIPs[1][0])[0] + '10'
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % lan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % lan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % lan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[0][0], self.tb_para['WANEM_DPIP6']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.wanIPs[0][0])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.wanIPs[0][0])

        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % lan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % lan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % lan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[1][0], self.tb_para['WANEM_DPIP7']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.wanIPs[1][0])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.wanIPs[1][0])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityDualHomeRouterToDualInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
