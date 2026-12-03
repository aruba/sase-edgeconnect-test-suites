import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeToDualHomeRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeToDualHomeRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3345:Change from Bridge to Dual Home Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tb_para['SP3_APPIP'], self.tgs[1]['app_ip']], [self.tb_para['SP5_APPIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]['datapath_ip']], [self.tb_para['TG9_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge.")
        ip = self.tb_para['SP3_APPIP']
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Dual Home Router mode.")
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s1 wan1 %s /24 nh %s1" % (self.tb_para['SP3_APPIP'], re.findall(r'.*\.', self.tb_para['SP3_APPIP'])[0], self.tb_para['SP5_APPIP'], re.findall(r'.*\.', self.tb_para['SP5_APPIP'])[0]))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.tb_para['SP3_APPIP'])
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 2000" % self.tb_para['SP3_APPIP'])
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 2000" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("write memory")

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityBridgeToDualHomeRouter(self):
        self.systemVxoaPortFlexibilityTemp()
