import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestTCAtabExport
]
class TestTCAtabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = TCATab()
        self.file_name = 'thresholdCrossingAlertReport_system-%m-%d-%Y.csv'
        self.file_title = 'Threshold Crossing Alerts Report'
        
    def test_TCAtabExport(self):
        self.reportExportTemp()
