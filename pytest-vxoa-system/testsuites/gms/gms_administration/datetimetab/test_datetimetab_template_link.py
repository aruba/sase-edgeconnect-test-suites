import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datatimetab,
    pytest.mark.test_datetimetab_template_link
]
class TestDateTimeTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on DateTime tab can navigate to the template tab.
    author: rwei
    """
    def init(self):
        self.report = DateTimeTab()
        self.temp = self.tg.el['link tn_datetime']
        
    def test_DateTimeTabTemplateLink(self):
        self.reportTemplateLinkTemp()
