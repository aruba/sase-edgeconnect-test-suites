import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeToRouterWithVlan,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeToRouterWithVlan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3267:Change from Bridge to Router with VLAN
    author: xkong
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],[self.tb_para['SP3_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge.")
        ip = self.wanIPs[0][0]
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Router mode with vlan.")
        ip = self.wanIPs[0][0]
        nextthop = re.findall(r'.*\.', ip)[0]+ '1'
        vid = self.tb_para['SP3_VLANID']
        vip = self.wanIPs[1][0]
        vnexthop = re.findall(r'.*\.', vip)[0] + '1'
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip,nextthop))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnexthop, vid))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % vip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % vip)
        self.spsessions[0].execute("write memory")

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityBridgeToRouterWithVlan(self):
        self.systemVxoaPortFlexibilityTemp()
