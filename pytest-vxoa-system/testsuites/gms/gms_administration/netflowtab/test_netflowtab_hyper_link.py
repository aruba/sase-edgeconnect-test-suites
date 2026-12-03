import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_hyper_link
]
class TestNetflowTabHyperLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on NetFlow tab can navigate to the target page.
    author:yizhang
    """
    def init(self):
        self.report = NetFlowTab()
        self.temp = self.tg.el['link tn_netflow']
        
    def test_NetflowTabHyperLink(self):
        self.reportTemplateLinkTemp()
