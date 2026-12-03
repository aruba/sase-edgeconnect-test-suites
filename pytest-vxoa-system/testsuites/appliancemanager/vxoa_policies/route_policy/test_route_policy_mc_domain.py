import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_domain
]
class TestRoutePolicyMcDomain(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1188:Verify all operation about "Domain" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox domain']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_domain']
        self.filter_str = ['baidu']
        
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_routePolicyMcDomain(self):
        self.vxoaPolicyMcSdTemp()
