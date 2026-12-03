import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.dhcpleasestab,
    pytest.mark.test_dhcpleasestab_edit_monuser
]
class TestDhcpleasesTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Dhcpleases Tab
    author: zzhou
    """
    def init(self):
        self.report = DhcpLeasesTab()
        
    def test_DhcpleasesTabEditMonuser(self):
        self.reportEditMonUserTemp()
