import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_3,
    pytest.mark.TestPortFlexibilityServerToDualInlineRouterWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToDualInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3223:Change from Server to Dual Inline Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.newLan0IP = self.drive_data['server_to_inlinerouter_lan0_ip'][0]
        self.newLan1IP = self.drive_data['server_to_inlinerouter_lan1_ip'][0]
        self.vm_config_required = True
        self.bonding_enabled = True
        self.flow_test_required = False
        self.verify_ip_table = True
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline', 'system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Inline Router mode.")
        self.spsessions[0].execute("system mode router")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.tgs[0]['app_ip'], self.tb_para['WANEM_DPIP1']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.tgs[0]['app_ip'])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.tgs[0]['app_ip'])
        
        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.tb_para['SP11_APPIP'], self.tb_para['WANEM_DPIP2']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.tb_para['SP11_APPIP'])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.tb_para['SP11_APPIP'])
        self.spsessions[0].execute("system routing inline")
        
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
        
        self.sps[0]['mgmt_addr'] = self.drive_data['new_mgmtip'][0]
    
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToDualInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
