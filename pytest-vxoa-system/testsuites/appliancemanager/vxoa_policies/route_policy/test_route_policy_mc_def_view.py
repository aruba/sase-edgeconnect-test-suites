import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.testRoutePolicyMcDefView
]
class TestRoutePolicyMcDefVeiw(VxoaPolicyMcDefViewTemp, unittest.TestCase):
    """
    Sel-1186:Verify default view of Match Criteria is right.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        
    def test_routePolicyMcDefView(self):
        self.vxoaPolicyMcDefViewTemp()
        
