import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToRouterWith1VLANWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToRouterWith1VLANWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3654:Change from Server to Router 1 VLAN with Bonding
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        self.reboot_required = True
        self.vm_config_required = True
        self.bonding_enabled = True
        self.flow_test_required = False

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Router with 1VLAN with bonding mode.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        vid = self.tb_para['SP10_VLANID']
        vip = self.tb_para['SP10_VLANIP']
        vnh = re.findall(r'.*\.', vip)[0] + '1'

        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnh, vid))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % vip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % vip)
        self.spsessions[0].execute("write memory")

        self.sps[0]['mgmt_addr'] = self.drive_data['new_mgmtip'][0]
    
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToRouterWith1VLANWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
