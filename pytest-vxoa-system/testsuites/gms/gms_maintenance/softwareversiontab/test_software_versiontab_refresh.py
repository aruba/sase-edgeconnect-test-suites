import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_05
]
class TestSoftwareVersionReportRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" and "Refresh from appliance" buttons.
    author: yizhang
    """
    def init(self):
        self.report = SoftwareVersionTab()
        
    def test_SoftwareVersionReportRefresh(self):
        self.reportRefreshTemp(config_req=False)
