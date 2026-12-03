import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_link
]
class TestACLSTabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify the function of hyper link 'Manage Access Lists with Templates' works well.
    author: yizhang
    """
    def init(self):
        self.report = ACLSTab()
        self.temp = self.tg.el['link tn_acls']
        
    def test_ACLSTabLink(self):
        self.reportTemplateLinkTemp()
