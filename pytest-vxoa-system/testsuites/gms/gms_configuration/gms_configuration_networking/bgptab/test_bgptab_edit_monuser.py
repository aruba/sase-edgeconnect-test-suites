import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_edit_monuser
]
class TestBgptabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in bgp tab
    author: zzhou
    """
    def init(self):
        self.report = BgpTab()

    def test_BgptabEditMonuser(self):
        self.reportEditMonUserTemp()
