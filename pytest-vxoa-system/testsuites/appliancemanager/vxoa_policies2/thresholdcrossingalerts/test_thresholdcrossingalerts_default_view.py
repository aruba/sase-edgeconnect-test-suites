import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_default_view
] 
class TestThresholdCrossingAlertsDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of "Threshold Crossing Alerts" is correct
    author: llei
    """
    def init(self):
        self.page = Thresholdcrossingalerts()
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
       
    def test_thresholdcrossingalerts_default_view(self):
        self.vxoaDefaultViewTemp()
        


