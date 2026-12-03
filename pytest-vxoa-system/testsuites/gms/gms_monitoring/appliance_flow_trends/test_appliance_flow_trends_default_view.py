import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.applianceflowtrends,
    pytest.mark.test_appliance_flow_trends_default_view,
    pytest.mark.sanity_test
]
class TestApplianceflowtrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify appliance flow trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = ApplianceFlowTrends()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())

        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)
        
    def test_ApplianceflowtrendsDefaultView(self):
        self.reportDefaultViewTemp()
