import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_ip_intelligence
]
class TestQoSPolicyMcIpIntelligence(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1222:Verify all operation about "IP Intelligence" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox ip_itl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_intel']
        self.rest_all_values =[]
        self.filter_str = ['Almac','Baidu Co']

    def genRandomInputValue(self):
        self.random_value = '*' + genRandomChar('alphabet', 8) + '*'
    
    def getRestMc(self):
        rest_data = self.page.parseQoSRest('no')['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_qosPolicyMcIpIntelligence(self):
        self.vxoaPolicyMcSdTemp()
