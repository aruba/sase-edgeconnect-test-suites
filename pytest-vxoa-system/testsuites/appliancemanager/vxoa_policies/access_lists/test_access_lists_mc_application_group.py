import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcApplicationGroup
]
class TestAccessListsMcApplicationGroup(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    Verify all operation about "Application Group" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox app_grp']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = []
        self.val_msg  = self.els['text val_msg_app_grp']

        self.filter_str = ['Coo', 'Edu']
        '''
        'sa':['Transactional', 'Saas', 'Wholesale_Trade', 'Immigration_and_Visas', 'Public_Health_and_Safety',
             'Disabled_and_Special_Needs'],
        '''

    def before(self):
        self.step.genStep('Get total applications by rest.')
        cag = ConfAppGroup()
        app_grp_list = [x[0] for x in cag.parseAGRest()]
        self.random_values = random.sample(app_grp_list, 2) + ['any']
        
        self.step.genStep('switch to access lists page.')
        self.page.menu.select()
        
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self, pri):
        rest_data = self.page.parseACLRest()[self.map_name]
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcApplicationGroup(self):
        self.vxoaPolicyMcIpbTemp()
