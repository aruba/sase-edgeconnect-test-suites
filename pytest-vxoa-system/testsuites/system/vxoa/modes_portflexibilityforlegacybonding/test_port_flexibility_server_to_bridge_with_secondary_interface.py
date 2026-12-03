import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToBridgeWithSecondaryInterface,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToBridgeWithSecondaryInterface(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3409:Change from Server to Bridge with Secondary Interface
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tgj", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'bridge'
        self.sec_ip = "%s%s" % (re.findall(r'.*\.', self.tgs[0]['app_ip'])[0], int(re.findall(r'.*\.(.*)', self.tgs[0]['app_ip'])[0])+1)
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']], [self.sec_ip, self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']]]
        self.flow_test_required = True
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Bridge with secondary interface mode.")
        ip = self.wanIPs[0][0]
        self.nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, self.nh))
        self.spsessions[0].execute("write memory")
    
    def configTgNetwork(self):
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (self.sec_ip, self.nh))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityServerToBridgeWithSecondaryInterface(self):
        self.systemVxoaPortFlexibilityTemp()
