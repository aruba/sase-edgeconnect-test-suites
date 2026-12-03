import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_edit_default_view
]
class TestAppGroupsTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Application Groups" Edit dialog is correct.
    author: rwei
    """
    def init(self):
        self.report = AppGroupsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_group']
        self.exp_btn_status = {self.report.vel['button def_add_grp']:True}
        
    def test_AppGroupsTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
