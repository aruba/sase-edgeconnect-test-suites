import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_edit_cancel
]
class TestAppGroupsTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Application Groups tab works well.
    author: yizhang
    """
    def init(self):
        self.report = AppGroupsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_group']
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_grp']).click()
    
    def getSettings(self):
        settings = []
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(self.report.vtb.data())
        return settings
        
    def test_AppGroupsTabEditCancel(self):
        self.gmsEditCancelTemp()
