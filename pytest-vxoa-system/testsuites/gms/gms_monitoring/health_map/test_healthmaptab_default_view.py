import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.healthmaptab,
    pytest.mark.test_healthmaptab_default_view,
    pytest.mark.sanity_test
]
class TestHealthmapTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify healthmap tab default view
    author: zzhou
    """
    def init(self):  
        self.report = HealthmapTab()
        self.exp_btn_status = {self.report.el['button def_refresh']:True, self.report.el['button def_alarm']:True, self.report.el['button def_packet_loss']:True, self.report.el['button def_latency']:True, self.report.el['button def_jitter']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath

        assert_true(self.report.be.icon(attr=self.report.el['icon image'],section=self.el_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon health_map'],section=self.el_section).is_displayed())
    
    def test_HealthmapTabDefaultView(self):
        self.reportDefaultViewTemp()
