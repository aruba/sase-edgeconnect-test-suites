import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.applicationtrends,
    pytest.mark.test_applicationtrends_default_view,
    pytest.mark.sanity_test
]
class TestApplicationtrendsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify application trends tab default view
    author: zzhou
    """
    def init(self):  
        self.report = ApplicationTrends()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}
        self.page =ApplicationBandwidth()

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        assert_true(self.report.be.select(section = self.el_section,num=4).is_displayed())
        assert_equal(self.drive_data['trafficetype'],self.report.be.select(section = self.el_section,num = 4).options)
        
    def after(self):
        assert_true(self.report.be.text(ui_name=self.report.el['text app_band'],section=self.el_section).is_displayed())

        self.step.genStep("click the text and check the turned page")
        tabnav = TabNav()
        self.step.genStep("Click '%s' text." % self.report.el['text app_band'])
        self.report.be.text(ui_name=self.report.el['text app_band'],section=self.el_section).click(5)
        
        self.step.genInfo("Verify only one '%s' tab is opened." % self.page.el['text title'])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.page.el['text title'] in opened_tabs)
        assert_equal(opened_tabs.count(self.page.el['text title']),1)
        
    def test_ApplicationtrendsDefaultView(self):
        self.reportDefaultViewTemp()
