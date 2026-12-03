import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.bannersreport,
    pytest.mark.test_banners_report_search
]
class TestBannersReportSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: xjiang 
    """
    def init(self):
        self.report = BannersTab()
        self.template_name = self.tg.el['link tn_banners']

    def config(self):
        els=self.tg.be.el['gms_templates_banners']
        self.tg.be.textarea(ui_name = els['textarea login_msg'], section=self.tg.be.icon(attr=els["icon input_section"]).loc).set(genRandomChar('alphabet', 8))
        self.tg.be.textarea(ui_name = els['textarea day_msg'], section=self.tg.be.icon(attr=els["icon input_section"]).loc).set(genRandomChar('alphabet', 8))
        
    def test_bannersReportSearch(self):
        self.reportSearchTemp(config_req=True)
