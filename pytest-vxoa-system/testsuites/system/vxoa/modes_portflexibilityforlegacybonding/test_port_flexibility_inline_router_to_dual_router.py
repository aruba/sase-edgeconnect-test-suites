import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityInlineRouterToDualRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityInlineRouterToDualRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3242:Change from Inline Router to Dual Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'router'
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']], [self.tb_para['SP5_APPIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]['datapath_ip']], [self.tb_para['TG9_DPIP'], self.tgs[1]['datapath_ip']]]
        
    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']
    
    def before(self):
        self.step.genStep("Pre-setup: switch to original mode - inline-router mode.")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[0][0], self.tb_para['WANEM_DPIP4']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.wanIPs[0][0])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.wanIPs[0][0])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Inline Router to Dual Router.")
        self.spsessions[0].execute("no system routing inline")
        #system mode router wan0 <redacted-ip> /24 nh <redacted-ip> wan1 <redacted-ip> /24 nh <redacted-ip>
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (self.tb_para['SP3_APPIP'], self.tb_para['WANEM_DPIP4'], self.tb_para['SP5_APPIP'], self.tb_para['WANEM_DPIP5']))
        self.spsessions[0].execute("write memory")

    def after(self):
        self.reboot_required = True
    
    def test_PortFlexibilityInlineRouterToDualRouter(self):
        self.systemVxoaPortFlexibilityTemp()
