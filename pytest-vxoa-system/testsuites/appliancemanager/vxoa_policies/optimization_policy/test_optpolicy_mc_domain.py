import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_mc_domain
]
class TestOptPolicyMcDomain(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    Verify all operation about "Domain" in window "Match Criteria" works well.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox domain']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_domain']
        '''
        self.rest_all_values = [u'*google.com', u'*youtube.com', u'*facebook.com', u'*baidu.com', u'*yahoo.com', u'*wikipedia.org', 
                                u'*amazon.com', u'*twitter.com', u'*qq.com', u'*live.com']
        '''
        self.filter_str = ['baidu', 'youtube-mp']
                                
    def before(self):
        self.step.genStep('Verify the default rule can not be deleted.')
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.page.waitWaitingDialogInvisiable()
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        self.step.genInfo(rest_data)
        self.rest_mc = rest_data[0][1]
        
    def test_optPolicyMcDomain(self):
        self.vxoaPolicyMcSdTemp()
