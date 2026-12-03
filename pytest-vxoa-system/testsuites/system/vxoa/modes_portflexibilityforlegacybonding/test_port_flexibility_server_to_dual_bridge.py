import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.TestPortFlexibilityServerToDualBridge,
    pytest.mark.running_on_vxa_vxb,
    pytest.mark.skip()
]
class TestPortFlexibilityServerToDualBridge(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3215:Change from Server to Dual Bridge
    author: xkong
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP10_APPIP"], self.tgs[1]['app_ip']],[self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']],[self.tb_para['TG11_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual bridge mode.")
        ip1 = self.wanIPs[0][0]
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.wanIPs[1][0]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s " % (ip1, nh1,ip2,nh2))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityServerToDualBridge(self):
        self.systemVxoaPortFlexibilityTemp()
