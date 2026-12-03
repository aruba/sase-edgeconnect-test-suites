import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_link
]
class TestNatpolicyTabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify the function of hyper link 'Manage NAT Policies with Templates' works well.
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(True)
        self.temp = self.tg.el['link tn_nat']
        
    def test_NatpolicyTabLink(self):
        self.reportTemplateLinkTemp()
