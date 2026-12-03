import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcIpIntelligence
]
class TestAccessListsMcIpIntelligence(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1236:Verify all operation about "IP Intelligence" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox ip_itl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_intel']
        self.filter_str = ['office365', 'Baidu Co']

    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def genRandomInputValue(self):
        self.random_value = '*' + genRandomChar('alphabet', 8) + '*'
    
    def getRestMc(self):
        rest_data = self.page.parseACLRest()[self.map_name]
        self.rest_mc = rest_data[0][1]
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcIpIntelligence(self):
        self.vxoaPolicyMcSdTemp()
