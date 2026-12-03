import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_edit_monuser
]
class TestVrrptabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in vrrp tab.
    author: zzhou
    """
    def init(self):
        self.report = VRRPTab()

    def test_VrrptabEditMonuser(self):
        self.reportEditMonUserTemp()
