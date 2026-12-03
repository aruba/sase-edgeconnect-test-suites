import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_export
]
class TestAppGroupsTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: xjiang
    """
    def init(self):
        self.report = AppGroupsTab()
        self.file_name = 'applicationGroupsReport-%m-%d-%Y.csv'

    def test_appGroupsTabExport(self):
        self.reportExportTemp()
