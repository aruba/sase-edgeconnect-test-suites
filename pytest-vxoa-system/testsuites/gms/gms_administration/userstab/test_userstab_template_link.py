import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_template_link
]
class TestUsersTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Users tab can navigate to the target page.
    author: wchen
    """
    def init(self):
        self.report = UsersTab()
        self.temp = self.tg.el['link tn_users']
        
    def test_usersTabTemplateLink(self):
        self.reportTemplateLinkTemp()
