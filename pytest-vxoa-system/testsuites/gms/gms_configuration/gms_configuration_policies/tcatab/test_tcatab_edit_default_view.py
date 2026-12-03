import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_default_view
]
class TestTCATabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in TCA Tab.
    author: rwei
    """
    def init(self):
        self.report = TCATab()
        self.report.vel = self.report.be.el['vxoa_conf_threshold_crossing_alert']
        
    def test_TCATabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
