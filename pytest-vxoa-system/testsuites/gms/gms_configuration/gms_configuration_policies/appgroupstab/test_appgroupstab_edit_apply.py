import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_edit_apply
]
class TestAppGroupsTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Application Groups tab works well.
    author: llei
    """
    def init(self):
        self.report = AppGroupsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_group']
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_grp']).click()
        self.conf_settings = [self.app_name,'Group1','']
        
    def test_AppGroupsTabEditApply(self):
        self.gmsEditApplyTemp()
