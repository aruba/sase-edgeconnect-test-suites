import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.latencytrends,
    pytest.mark.test_latency_trends_default_view,
    pytest.mark.sanity_test
]
class TestLatencytrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify latency trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = LatencyTrends()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath

    def test_LatencytrendsDefaultView(self):
        self.reportDefaultViewTemp()
