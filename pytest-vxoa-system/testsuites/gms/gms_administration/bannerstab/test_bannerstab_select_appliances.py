import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_select_appliances
]
class TestBannersTabSelectAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Banners report is correct when selecting different appliances.
    author: xjiang 
    """
    def init(self):
        self.report = BannersTab()

    def config(self):
        els=self.tg.be.el['gms_templates_banners']
        self.tg.be.textarea(ui_name = els['textarea login_msg'], section=self.tg.be.icon(attr=els["icon input_section"]).loc).set(genRandomChar('alphabet', 8))
        self.tg.be.textarea(ui_name = els['textarea day_msg'], section=self.tg.be.icon(attr=els["icon input_section"]).loc).set(genRandomChar('alphabet', 8))
        
    def test_bannersTabSelectAppliances(self):
        self.reportSelAppliancesTemp(config_req=True)
