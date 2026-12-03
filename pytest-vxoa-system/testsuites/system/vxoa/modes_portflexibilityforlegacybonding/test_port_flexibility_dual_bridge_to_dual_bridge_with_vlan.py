import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeToDualBridgeWithVLAN,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeToDualBridgeWithVLAN(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3250:Change from Dual Bridge to Dual Bridge with VLAN
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']], [self.tb_para['SP3_VLANIP'], self.tgs[1]['app_ip']], 
                       [self.tb_para['SP5_APPIP'], self.tgs[1]['app_ip']], [self.tb_para['SP5_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tb_para['TG5_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = False

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['no interface bvi0.%s' % self.tb_para['SP3_VLANID'], 'no interface bvi1.%s' % self.tb_para['SP5_VLANID']]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Bridge with VLAN mode.")
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s1" % (self.tb_para['SP3_VLANID'], self.tb_para['SP3_VLANIP'], re.findall(r'.*\.', self.tb_para['SP3_VLANIP'])[0]))
        self.spsessions[0].execute("interface bvi1.%s ip address %s /24 nexthop %s1" % (self.tb_para['SP5_VLANID'], self.tb_para['SP5_VLANIP'], re.findall(r'.*\.', self.tb_para['SP5_VLANIP'])[0]))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityDualBridgeToDualBridgeWithVLAN(self):
        self.systemVxoaPortFlexibilityTemp()
