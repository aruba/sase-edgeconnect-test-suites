import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.tunnelbandwidthpiecharts,
    pytest.mark.test_tunnel_bandwidth_pie_charts_default_view,
    pytest.mark.sanity_test
]
class TestTunnelbandwidthpiechartsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify tunnel bandwidth pie charts tab default view
    author: zzhou
    """
    def init(self):  
        self.report = TunnelBandwidthPieCharts()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        
        assert_true(self.drive_data['gradu'],self.report.be.select(ui_name=self.report.el['select def_granularity'],section = self.el_section).options)
        for i in range(0,4):
            assert_true(self.drive_data['data'][i] in self.report.be.icon(attr=self.report.el['icon contain'],ignore_hidden=True).text)

    def test_TunnelbandwidthpiechartsDefaultView(self):
        self.reportDefaultViewTemp()
