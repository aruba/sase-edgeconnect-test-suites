import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_edit_default_view
]
class TestRoutePolicyTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in Route Policy tab.
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.report.vel = self.report.be.el['vxoa_conf_route_policy']
        self.exp_btn_status = {self.report.vel['button def_add_map']:True, self.report.vel['button def_del_map']:False, 
                               self.report.vel['button def_rename_map']:True, self.report.vel['button def_add_entry']:True}
        
    def test_RoutePolicyTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
