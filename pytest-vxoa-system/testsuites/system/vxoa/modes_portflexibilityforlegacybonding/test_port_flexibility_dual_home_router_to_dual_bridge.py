import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToDualBridge,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToDualBridge(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3269: Change from Dual Home Router to Dual Bridge
    author: xkong
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP3_APPIP"], self.tgs[1]['app_ip']],[self.tb_para["SP5_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tb_para["TG5_DPIP"], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def before(self):
        self.step.genStep("Pre-setup: switch to original mode -dual-home-router mode.")
        ip0 = self.wanIPs[0][0]
        ip1 = self.wanIPs[1][0]
        nexthopwan0 = re.findall(r'.*\.', ip0)[0] + '1'
        nexthopwan1 = re.findall(r'.*\.', ip1)[0] + '1'
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip0, nexthopwan0,ip1,nexthopwan1))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip0)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 2000" % ip0)
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 2000" % ip1)
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Change to dual bridge mode on appliance")
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s"%(self.tb_para["SP3_APPIP"], self.__getNextHop(self.tb_para["SP3_APPIP"]),self.tb_para["SP5_APPIP"], self.__getNextHop(self.tb_para["SP5_APPIP"])))
        self.spsessions[0].execute("write memory")

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def test_PortFlexibilityDualHomeRouterToDualBridge(self):
        self.systemVxoaPortFlexibilityTemp()



