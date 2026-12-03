import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dual_flat_bridge_simple
]
class TestDeploymentModeDualFlatBridgeSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-157: Verify mode: Dual flat bridge
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        prefix = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1 = "%s.10/24" % prefix
        nh1 = "%s.1" % prefix
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        lanif2 = 'lan1'
        wanif2 = 'wan1'
        ipmask2 = "%s.20/24" % prefix
        nh2 = "%s.2" % prefix
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        
        self.new_conf = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]]]
        
    def test_DeploymentModeDualFlatBridgeSimple(self):
        self.vxoaDeploymentModeTemp()
