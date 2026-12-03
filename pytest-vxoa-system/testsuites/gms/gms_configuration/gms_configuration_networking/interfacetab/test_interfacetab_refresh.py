import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_refresh
]
class TestInterfaceTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: rwei
    """
    def init(self):
        self.report = InterfaceTab()
        
    def before(self):
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()

    def test_interfaceTabRefresh(self):
        self.reportRefreshTemp(config_req = False)
