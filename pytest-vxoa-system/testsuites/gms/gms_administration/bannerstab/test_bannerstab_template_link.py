import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_template_link
]
class TestBannersTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Banners report can navigate to the template tab
    author: xjiang 
    """
    def init(self):
        self.report = BannersTab()
        self.temp = self.tg.el['link tn_banners']

    def test_bannersTabTemplateLink(self):
        self.reportTemplateLinkTemp()
