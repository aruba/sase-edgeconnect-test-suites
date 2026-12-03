import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabHyperLink
]
class TestLoggingTabHyperLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Logging tab can navigate to the target page.
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        self.temp = self.tg.el['link tn_logging']
        
    def test_LoggingTabHyperLink(self):
        self.reportTemplateLinkTemp()
