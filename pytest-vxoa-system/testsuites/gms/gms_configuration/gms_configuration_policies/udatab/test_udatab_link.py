import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_link
]
class TestUDAtabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify the function of hyper link 'Manage User Defined Applications with Templates' works well.
    author: rwei
    """
    def init(self):
        self.report = UDATab()
        self.temp = self.tg.el['link tn_uda']
        
    def test_UDAtabLink(self):
        self.reportTemplateLinkTemp()
