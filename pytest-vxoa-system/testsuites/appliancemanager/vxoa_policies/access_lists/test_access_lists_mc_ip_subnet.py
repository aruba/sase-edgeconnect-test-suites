import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcIpSubnet
]
class TestAccessListsMcIpSubnet(VxoaPolicyMcIpSubnetTemp, unittest.TestCase):
    """
    sel-1244:Verify all operation about "IP/Subnet" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        
    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self):
        rest_data = self.page.parseACLRest()[self.map_name]
        self.rest_mc = rest_data[0][1]
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcIpSubnet(self):
        self.vxoaPolicyMcIpSubnetTemp()
