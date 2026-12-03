import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeToDualInlineRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeToDualInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3276:Change from Dual Bridge to Dual Inline Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.newLan1IP = self.drive_data['bridge_to_inlinerouter_lan1_ip'][0]
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge to Dual Inline-Router with bonding mode.")
        self.spsessions[0].execute("system mode router")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.tb_para['SP3_APPIP'], self.tb_para['WANEM_DPIP4']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['SP3_APPIP'])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.tb_para['SP3_APPIP'])

        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.tb_para['SP5_APPIP'], self.tb_para['WANEM_DPIP5']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityDualBridgeToDualInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
