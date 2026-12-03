import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.discoveredappliances,
    pytest.mark.test_discovered_appliances_default_view,
    pytest.mark.sanity_test
]
class TestDiscoveredappliancesDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify discovered appliances tab default view
    author: zzhou
    """
    def init(self):  
        self.report = DiscoveredAppliances()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath

    def test_DiscoveredappliancesDefaultView(self):
        self.reportDefaultViewTemp()
