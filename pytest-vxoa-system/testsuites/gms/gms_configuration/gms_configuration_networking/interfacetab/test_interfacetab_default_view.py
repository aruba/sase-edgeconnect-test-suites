import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_default_view,
    pytest.mark.sanity_test
]
class TestInterfaceTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of the interface tab
    author: rwei
    """
    def init(self):
        self.report = InterfaceTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True, self.report.el['button def_select_an_action']:True}
    
    def test_interfaceTabDefaultView(self):
        self.reportDefaultViewTemp()
