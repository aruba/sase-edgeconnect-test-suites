import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.wccptab,
    pytest.mark.test_wccptab_edit_monuser
]
class TestWccpTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in wccp tab.
    author: zzhou
    """
    def init(self):
        self.report = WccpTab()

    def test_WccpTabEditMonuser(self):
        self.reportEditMonUserTemp()
