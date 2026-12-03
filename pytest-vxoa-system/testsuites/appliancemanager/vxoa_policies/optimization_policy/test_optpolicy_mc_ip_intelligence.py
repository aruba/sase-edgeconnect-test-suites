import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_mc_ip_intelligence
]
class TestOptPolicyMcIpIntelligence(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    Verify all operation about "IP Intelligence" in window "Match Criteria" works well.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox ip_itl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_intel']
        self.rest_all_values =[]
        self.filter_str = ['4dy','comforth']
        
    def genRandomInputValue(self):
        self.random_value = '*' + genRandomChar('alphabet', 8) + '*'
        
    def before(self):
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def getRestMc(self):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_optPolicyMcIpIntelligence(self):
        self.vxoaPolicyMcSdTemp()
