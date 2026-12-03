import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dual_flat_bridge_vlan
]
class TestDeploymentModeDualFlatBridgeVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-158: Verify mode: Dual flat bridge + VLANs
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        lanif1 = lanif2 = 'lan0'
        lanif3 = lanif4 = 'lan1'
        wanif1 = wanif2 = 'wan0'
        wanif3 = wanif4 = 'wan1'
        vlan1 = vlan3 = ''
        vlan2 = vlan4 = str(random.randint(1,4094))
        fw1 = fw2 = fw3 = fw4 = 'Allow All'
        nat1 = nat2 = nat3 = nat4 = False
        ipmask1 = "%s.10/24" % prefix1
        nh1 = "%s.1" % prefix1
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        ipmask2 = "%s.20/24" % prefix2
        nh2 = "%s.2" % prefix2
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        ipmask3 = "%s.30/24" % prefix1
        nh3 = "%s.3" % prefix1
        lanlb3 = self.genLLB()
        wanlb3 = self.genWLB()
        ipmask4 = "%s.40/24" % prefix2
        nh4 = "%s.4" % prefix2
        lanlb4 = self.genLLB()
        wanlb4 = self.genWLB()
        self.new_conf = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]],
                         [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]]]
        
    def test_DeploymentModeDualFlatBridgeVlan(self):
        self.vxoaDeploymentModeTemp()
