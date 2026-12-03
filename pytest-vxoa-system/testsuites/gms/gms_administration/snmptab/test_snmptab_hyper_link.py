import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.TestSNMPTabHyperLink
]
class TestSNMPTabHyperLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on SNMP tab can navigate to the target page.
    author:yizhang
    """
    def init(self):
        self.report = SNMPTab()
        self.temp = self.tg.el['link tn_snmp']
        
    def test_SNMPTabHyperLink(self):
        self.reportTemplateLinkTemp()
