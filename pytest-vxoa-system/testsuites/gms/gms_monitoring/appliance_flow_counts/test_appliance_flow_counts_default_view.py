import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.applianceflowcounts,
    pytest.mark.test_appliance_flow_counts_default_view,
    pytest.mark.sanity_test
]
class TestApplianceflowcountsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify appliance flow counts tab default view
    author: zzhou
    """
    def init(self):  
        self.report = ApplianceFlowCounts()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())

        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)
        assert_equal(self.drive_data['gradu'],self.report.be.select(ui_name=self.report.el['select def_granularity'],section = self.el_section).options)
        
    def test_ApplianceflowcountsDefaultView(self):
        self.reportDefaultViewTemp()
