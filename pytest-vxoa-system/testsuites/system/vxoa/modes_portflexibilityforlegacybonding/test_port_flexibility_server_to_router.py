import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityServerToRouter,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3216:Change from Server to Router
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Router mode.")
        ip = self.wanIPs[0][0]
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("write memory")

    def configTgNetwork(self):
        self.tgs_info[9]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[9]['tgsess'].execute("ifdown eth1:1")

    def test_PortFlexibilityServerToRouter(self):
        self.systemVxoaPortFlexibilityTemp()
