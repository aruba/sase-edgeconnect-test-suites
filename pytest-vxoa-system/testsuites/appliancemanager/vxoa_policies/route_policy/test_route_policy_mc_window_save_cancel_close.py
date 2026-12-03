import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicyMcWindowSaveCancelClose
]
class TestRoutePolicyMcWindowSaveCancelClose(VxoaPolicyMcWindowSaveCancelCloseTemp, unittest.TestCase):
    """
    sel-1201:Verify buttons save, cancle and close work well in window "Match Criteria".
    author: yizhang
    """
    def init(self):
        self.page = Route()
        
    def test_routePolicyMcWindowSaveCancelClose(self):
        self.vxoaPolicyMcWindowSaveCancelCloseTemp()
