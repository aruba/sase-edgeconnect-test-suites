import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeWithVlanToRouterWithBondingWithVlan,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeWithVlanToRouterWithBondingWithVlan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3266:Change from Bridge with VLAN to Router with Bonding with VLAN
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'router'
        self.reboot_required = True
        self.flow_test_required = False
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ["system bonding disable"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge with vlan.")
        ip = self.tb_para["SP3_APPIP"]
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")
        self.step.genStep("Add VLAN to Bridge.")
        nexthop = re.findall(r'.*\.', self.tb_para['SP3_VLANIP'])[0] + '1'
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.tb_para['SP3_VLANID'], self.tb_para['SP3_VLANIP'], nexthop))
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge with vlan to Router mode with bonding with vlan.")
        nexthop = re.findall(r'.*\.', self.tb_para['SP3_APPIP'])[0] + '1'
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (self.tb_para["SP3_APPIP"], nexthop))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def configTgNetwork(self):
        nexthop = re.findall(r'.*\.', self.tb_para['SP3_VLANIP'])[0] + '1'
        self.spsessions[0].execute("interface bwan0.%s ip address %s /24 nexthop %s" % (self.tb_para['SP3_VLANID'], self.tb_para['SP3_VLANIP'], nexthop))
        self.spsessions[0].execute("write memory")
    
    def restoreTgNetwork(self):
        pass

    def test_PortFlexibilityBridgeWithVlanToRouterWithBondingWithVlan(self):
        self.systemVxoaPortFlexibilityTemp()
