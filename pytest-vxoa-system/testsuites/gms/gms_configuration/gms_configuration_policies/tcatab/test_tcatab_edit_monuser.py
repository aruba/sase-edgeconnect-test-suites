import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_monuser
]
class TestTCAtabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in TCA tab.
    author: zzhou
    """
    def init(self):
        self.report = TCATab()
    
    def test_TCAtabEditMonuser(self):
        self.reportEditMonUserTemp()
