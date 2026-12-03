import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_edit_monuser
]
class TestSslforsaasTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Ssl for saas Tab
    author: zzhou
    """
    def init(self):
        self.report = SslforsaasTab()

    def test_SslforsaasTabEditMonuser(self):
        self.reportEditMonUserTemp()
        
