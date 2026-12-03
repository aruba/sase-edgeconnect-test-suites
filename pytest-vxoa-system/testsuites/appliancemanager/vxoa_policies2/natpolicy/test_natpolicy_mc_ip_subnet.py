import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_ip_subnet
]
class TestNATPolicyMcIpSubnet(VxoaPolicyMcIpSubnetTemp, unittest.TestCase):
    """
    sel-1261:Verify all operation about "IP/Subnet" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Nat()
        
    def before(self):
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self):
        rest_data = rest_data = self.page.getMapsDataFromRest()['map1']
        self.rest_mc = rest_data[0][1]
    
    def test_natpolicy_mc_ip_subnet(self):
        self.vxoaPolicyMcIpSubnetTemp()
