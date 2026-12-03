import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_mc_geo_loc
]
class TestOptPolicyMcGeoLoc(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    Verify all operation about "Geo Location" in window "Match Criteria" works well.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox geo_loc']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_geo']
        '''
        self.rest_all_values = [u'Australia', u'China', u'Japan', u'Thailand', u'United States', u'Malaysia', u'Republic of Korea', u'India', u'Taiwan',u'Hong Kong', u'Philippines', u'France']
        '''
        self.filter_str = ['unit','taiwan']

    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
        
    def before(self):
        self.step.genStep('Verify the default rule can not be deleted.')
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_optPolicyMcGeoLoc(self):
        self.vxoaPolicyMcSdTemp()
