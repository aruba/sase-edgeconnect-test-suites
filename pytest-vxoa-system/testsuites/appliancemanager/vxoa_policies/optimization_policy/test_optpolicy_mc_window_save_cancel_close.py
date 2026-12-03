import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyMcWindowSaveCancelClose
]
class TestOptPolicyMcWindowSaveCancelClose(VxoaPolicyMcWindowSaveCancelCloseTemp, unittest.TestCase):
    """
    sel-1251:Verify buttons save, cancle and close work well in window "Match Criteria".
    author: yizhang
    """
    def init(self):
        self.page = Optimization()
        
    def test_optPolicyMcWindowSaveCancelClose(self):
        self.vxoaPolicyMcWindowSaveCancelCloseTemp()
