import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_edit_monuser
]
class TestNetflowtabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in netflow tab
    author: zzhou
    """
    def init(self):
        self.report = NetFlowTab()
        
    def test_NetflowtabEditMonuser(self):
        self.reportEditMonUserTemp()
