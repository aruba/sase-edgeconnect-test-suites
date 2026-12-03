import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_export
]
class TestRoutePolicyTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.file_name = 'routeMapsReport-%m-%d-%Y.csv'
        
    def test_RoutePolicyTabExport(self):
        self.reportExportTemp()
