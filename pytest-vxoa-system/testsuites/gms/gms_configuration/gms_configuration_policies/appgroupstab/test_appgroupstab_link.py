import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_link
]
class TestAppGroupsTabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Application Groups tab can navigate to the Application Groups template.
    author: xjiang 
    """
    def init(self):
        self.report = AppGroupsTab()
        self.temp = self.tg.el['link tn_app_groups']
        
    def test_appGroupsTabLink(self):
        self.reportTemplateLinkTemp()
