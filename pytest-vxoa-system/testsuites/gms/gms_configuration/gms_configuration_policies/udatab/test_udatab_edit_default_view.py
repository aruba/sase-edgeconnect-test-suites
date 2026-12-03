import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_default_view
]
class TestUDATabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in UDA Tab.
    author: rwei
    """
    def init(self):
        self.report = UDATab()
        self.report.vel = self.report.be.el['vxoa_conf_app_user_defined']
        self.exp_btn_status = {self.report.vel['button def_add_entry']:True}
        
    def test_UDATabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
