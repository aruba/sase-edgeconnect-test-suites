import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabClickHyperLink
]
class TestTunnelstabClickHyperLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify navigate to templates tab when clicking on link in tunnels tab.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.temp = self.tg.el['link tn_tunnel']
        
    def before(self):
        self.head_bar_sec = self.report.be.icon(attr=self.report.el['icon filter_ctn']).xpath
        
    def test_TunnelstabClickHyperLink(self):
        self.reportTemplateLinkTemp()
