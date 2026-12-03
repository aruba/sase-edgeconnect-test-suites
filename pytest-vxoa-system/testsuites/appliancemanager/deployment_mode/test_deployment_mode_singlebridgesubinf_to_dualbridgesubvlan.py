import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_singlebridgesubinf_to_dualbridgesubvlan
]
class TestDeploymentModeSingleBridgeSubinfToDualBridgeSubvlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1136: Single Bridge with Sub-interfaces -> Dual Bridge with VLANs
    author: rwei
    """
    def init(self):
        self.reboot = False
        
        self.mode1 = self.dep.el['button def_bridge']
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        self.new_conf1 = [[self.old_rest[0][0],[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
        self.mode2 = self.dep.el['button def_bridge']
        lanif2 = 'lan0'
        wanif2 = 'wan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(1000,2000))
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        lanif3 = 'lan1'
        wanif3 = 'wan1'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        lanif4 = 'lan1'
        wanif4 = 'wan1'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = str(random.randint(3000,4000))
        lanlb4 = self.genLLB()
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf2 = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]],
                          [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]]]
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.reboot = True
        self.configAndVerify(self.mode2, self.new_conf2)
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeSingleBridgeSubinfToDualBridgeSubvlan(self):
        self.vxoaDeploymentModeTemp()
