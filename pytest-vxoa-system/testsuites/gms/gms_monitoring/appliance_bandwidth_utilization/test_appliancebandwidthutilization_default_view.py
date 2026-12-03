import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.appliancebandwidthutilization,
    pytest.mark.test_appliancebandwidthutilization_default_view,
    pytest.mark.sanity_test
]
class TestAppliancebandwidthUtilizationDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify appliance bandwidth utilization tab default view
    author: zzhou
    """
    def init(self):  
        self.report = ApplianceBandwidthUtilization()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())

        assert_equal(self.drive_data['top'],self.report.be.select(ui_name=self.report.el['select def_top'],section = self.el_section).options)
        assert_equal(self.drive_data['gradu'],self.report.be.select(ui_name=self.report.el['select def_granularity'],section = self.el_section).options)
        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)
    
    def test_AppliancebandwidthutilizationDefaultView(self):
        self.reportDefaultViewTemp()
