import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_cancel
]
class TestUDATabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in UDA tab works well.
    author: yizhang
    """
    def init(self):
        self.report = UDATab()
        self.report.vel = self.report.be.el['vxoa_conf_app_user_defined']
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
    
    def getSettings(self):
        settings = []
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(self.report.vtb.data())
        return settings
        
    def test_UDATabEditCancel(self):
        self.gmsEditCancelTemp()
