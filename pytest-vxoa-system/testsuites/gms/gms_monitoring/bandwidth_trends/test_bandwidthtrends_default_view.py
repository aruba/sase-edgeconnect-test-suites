import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.bandwidthtrends,
    pytest.mark.test_bandwidthtrends_default_view,
    pytest.mark.sanity_test
]
class TestBandwidthTrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify bandwidth trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = BandwidthTrends()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())
        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)
        
        self.step.genStep("verify the system name under bandwidth trends")
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp2_sess = ApplianceSession(self.sp2)
        sp1_name = getSystemInfo(self.sp1_sess)["System Name"]
        sp2_name = getSystemInfo(self.sp2_sess)["System Name"]
        
        assert_true(sp1_name in self.report.be.icon(attr=self.report.el['icon app_charts']).text)
        assert_true(sp2_name in self.report.be.icon(attr=self.report.el['icon app_charts']).text)
        
        self.sp1_sess.close()
        self.sp2_sess.close()
        
    def test_BandwidthTrendsDefaultView(self):
        self.reportDefaultViewTemp()
