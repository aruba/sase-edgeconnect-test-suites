import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.dscptrends,
    pytest.mark.test_dscp_trends_default_view,
    pytest.mark.sanity_test
]
class TestDscptrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify dscp trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = DscpTrends()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())
        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)

    def test_DscptrendsDefaultView(self):
        self.reportDefaultViewTemp()
