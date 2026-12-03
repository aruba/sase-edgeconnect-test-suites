import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQoSPolicyMcWindowSaveCancelClose
]
class TestQoSPolicyMcWindowSaveCancelClose(VxoaPolicyMcWindowSaveCancelCloseTemp, unittest.TestCase):
    """
    sel-1232:Verify buttons save, cancle and close work well in window "Match Criteria".
    author: yizhang
    """
    def init(self):
        self.page = QoS()
    
    def test_qospolicyMcWindowSaveCancelClose(self):
        self.vxoaPolicyMcWindowSaveCancelCloseTemp()
