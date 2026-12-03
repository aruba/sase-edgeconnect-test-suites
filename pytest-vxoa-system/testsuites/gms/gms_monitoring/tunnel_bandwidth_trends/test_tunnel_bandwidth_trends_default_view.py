import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.tunnelbandwidthtrends,
    pytest.mark.test_tunnel_bandwidth_trends_default_view,
    pytest.mark.sanity_test
]
class TestTunnelbandwidthtrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify tunnel bandwidth trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = TunnelBandwidthTrends()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath

    def test_TunnelbandwidthtrendsDefaultView(self):
        self.reportDefaultViewTemp()
