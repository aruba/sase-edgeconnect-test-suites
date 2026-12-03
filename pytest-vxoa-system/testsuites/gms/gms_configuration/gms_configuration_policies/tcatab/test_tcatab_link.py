import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestTCAtabClickHyperLink
]
class TestTCAtabClickHyperLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify the function of hyper link 'Manage TCAs with Templates' works well.
    author: bdong
    """
    def init(self):
        self.report = TCATab()
        self.temp = self.tg.el['link tn_tca']
        
    def test_TCAtabClickHyperLink(self):
        self.reportTemplateLinkTemp()
