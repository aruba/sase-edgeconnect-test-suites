import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcGeoLoc
]
class TestAccessListsMcGeoLoc(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1238:Verify all operation about "Geo Location" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox geo_loc']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_geo']
        self.rest_all_values = self.drive_data['def_geo_loc_vals']
        self.filter_str = ['Unit','Taiwan']
        
    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.parseACLRest()[self.map_name]
        self.rest_mc = rest_data[0][1]
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcGeoLoc(self):
        self.vxoaPolicyMcSdTemp()
