import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_domain
]
class TestQoSPolicyMcDomain(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1223:Verify all operation about "Domain" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox domain']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_domain']
        self.rest_all_values = ['*google.com', '*youtube.com', '*facebook.com', '*baidu.com', '*yahoo.com', '*wikipedia.org', 
                                '*amazon.com', '*twitter.com', '*qq.com', '*live.com']
        self.filter_str = ['baidu','fc2.']
        
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.parseQoSRest('no')['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_QoSPolicyMcDomain(self):
        self.vxoaPolicyMcSdTemp()
