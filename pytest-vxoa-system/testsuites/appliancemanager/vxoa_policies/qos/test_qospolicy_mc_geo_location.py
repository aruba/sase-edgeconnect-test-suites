import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_geo_loc
]
class TestQoSPolicyMcGeoLoc(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1224:Verify all operation about "Geo Location" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox geo_loc']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_geo']
        self.rest_all_values = ['Australia', 'China', 'Japan', 'Thailand', 'United States', 'Malaysia', 'Republic of Korea', 'India', 'Taiwan', 'Hong Kong', 'Philippines', 'France']
        self.filter_str = ['Ind','Jap']
        
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.parseQoSRest('no')['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_qosPolicyMcGeoLoc(self):
        self.vxoaPolicyMcSdTemp()
