import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestTCAtabUpdate
]
class TestTCAtabUpdate(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" and "Refresh from appliance" buttons.
    author: bdong
    """
    def init(self):
        self.report = TCATab()
    
    def test_TCAtabUpdate(self):
        self.reportRefreshTemp(False)
