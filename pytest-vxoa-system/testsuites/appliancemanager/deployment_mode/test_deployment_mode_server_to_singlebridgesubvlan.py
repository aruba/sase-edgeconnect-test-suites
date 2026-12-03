import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_server_to_singlebridgesubvlan
]
class TestDeploymentModeServerToSingleBridgeSubvlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1146: Server -> Single Bridge with VLANs
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_server']
        label = self.genWLB()
        nat = False
        self.new_conf1 = [label, nat]
        
        self.mode2 = self.dep.el['button def_bridge']
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        lanif2 = 'lan0'
        wanif2 = 'wan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(1,4094))
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        self.new_conf2 = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]]]
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.configAndVerify(self.mode2, self.new_conf2)
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeServerToSingleBridgeSubvlan(self):
        self.vxoaDeploymentModeTemp()
