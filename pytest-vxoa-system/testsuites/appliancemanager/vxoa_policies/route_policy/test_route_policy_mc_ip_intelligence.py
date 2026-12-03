import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_ip_intelligence
]
class TestRoutePolicyMcIpIntelligence(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    Sel-1187:Verify all operation about "IP Intelligence" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox ip_itl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_intel']
        self.filter_str = None
        
    def genRandomInputValue(self):
        self.random_value = '*' + genRandomChar('alphabet', 8) + '*'
    
    def getRestMc(self):
        rest_data = self.page.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))['map1']
        self.rest_mc = rest_data[0][1]
        
    def test_routePolicyMcIpIntelligence(self):
        self.vxoaPolicyMcSdTemp()
