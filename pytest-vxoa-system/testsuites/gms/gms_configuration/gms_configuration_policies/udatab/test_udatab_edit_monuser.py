import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_monuser
]
class TestUDAtabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in UDA tab.
    author: zzhou
    """
    def init(self):
        self.report = UDATab()
    
    def test_UDAtabEditMonuser(self):
        self.reportEditMonUserTemp()
