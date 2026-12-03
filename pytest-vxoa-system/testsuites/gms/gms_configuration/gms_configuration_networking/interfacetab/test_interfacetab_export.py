import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_export
]
class TestInterfaceTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = InterfaceTab()
        self.file_name = 'interfacesReport-%m-%d-%Y.csv'
        self.file_title = 'Interfaces Report'
        
    def test_interfaceTabExport(self):
        self.reportExportTemp(config_req = False)
