import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_click_link
]
class TestRoutePolicyTabClickLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify navigate to templates tab when clicking on link in Route Policy tab
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.temp = self.tg.el['link tn_route_policies']
        
    def test_routePolicyTabClickLink(self):
        self.reportTemplateLinkTemp()
