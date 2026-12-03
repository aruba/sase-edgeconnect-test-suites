import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_template_link
]
class TestAuthenticationReportTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on authentication view of 'Auth RADIUS TACACS' tab can navigate to the target page.
    author: wchen
    """
    def init(self):
        self.report = AuthTab()
        self.temp = self.tg.el['link tn_auth_radius_tacacs']
        
    def test_authenticationReportTemplateLink(self):
        self.reportTemplateLinkTemp()
