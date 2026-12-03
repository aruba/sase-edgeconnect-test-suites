import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaasstab_template_link
]
class TestsslforsaasTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Ssl for saas Tab can navigate to the target page.
    author: zzhou
    """
    def init(self):
        self.report = SslforsaasTab()
        self.temp = self.tg.el['link tn_sslforsaas']
        
    def test_SslforsaastabTemplateLink(self):
        self.reportTemplateLinkTemp()
