import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_template_link
]
class TestShaperTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Shaper tab can navigate to the target page.
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()
        self.temp = self.tg.el['link tn_shaper']
        
    def test_shaperTabTemplateLink(self):
        self.reportTemplateLinkTemp()
