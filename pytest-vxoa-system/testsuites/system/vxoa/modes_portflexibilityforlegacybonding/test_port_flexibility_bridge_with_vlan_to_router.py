import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeWithVlanToRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeWithVlanToRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3268:Change from Bridge with VLAN to Router
    author: xkong
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tb_para["SP3_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]["datapath_ip"].strip()]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge with vlan.")
        ip = self.wanIPs[0][0]
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")
        self.step.genStep("Add VLAN to Bridge.")
        nexthop = re.findall(r'.*\.', self.tb_para['SP3_VLANIP'])[0] + '1'
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.tb_para['SP3_VLANID'], self.tb_para['SP3_VLANIP'], nexthop))
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge with vlan to Router mode.")
        nexthop = re.findall(r'.*\.', self.tb_para['SP3_APPIP'])[0] + '1'
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (self.tb_para["SP3_APPIP"], nexthop))
        self.spsessions[0].execute("write memory")

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityBridgeWithVlanToRouter(self):
        self.systemVxoaPortFlexibilityTemp()
