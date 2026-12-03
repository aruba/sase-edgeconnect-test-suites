import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dual_bridge_mainvlan
]
class TestDeploymentModeDualBridgeMainVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-159: Verify mode: Dual bridge with only VLANs as the bridges
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = str(random.randint(1,2000))
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        lanif2 = 'lan1'
        wanif2 = 'wan1'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(3000,4000))
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        
        self.new_conf = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]]]
        
    def test_DeploymentModeDualBridgeMainVlan(self):
        self.vxoaDeploymentModeTemp()
