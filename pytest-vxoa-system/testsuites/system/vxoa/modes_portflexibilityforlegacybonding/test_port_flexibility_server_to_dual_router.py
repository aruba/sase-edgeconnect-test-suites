import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityServerToDualRouter,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToDualRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3218:Change from Server to Dual Router
    author: xkong
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],[self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],[self.tb_para['TG12_DPIP'], self.tgs[1]['datapath_ip']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Router mode.")
        ip1 = self.wanIPs[0][0]
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.wanIPs[1][0]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1,nh1,ip2,nh2))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityServerToDualRouter(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")