import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_edit_default_view
]
class TestNatpolicyTabBasicEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Nat policies Edit dialog on Basic page
    author: rwei
    """
    def init(self):
        self.report = NatpolicyTab(True)
        self.report.vel = self.report.be.el['vxoa_conf_nat_policy']
        self.exp_btn_status = {self.report.vel['button def_add_map']:True,self.report.vel['button def_rename_map']:True,
                               self.report.vel['button def_del_map']:False,self.report.vel['button def_add_entry']:True}
        self.def_keys = [' def_','checkbox nat_inbound','checkbox nat_outbound','checkbox fallback','checkbox active','select ']
        
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_basic']).click()
        
    def extra(self):
        self.report.be.icon(attr=self.report.vel['icon adv_btn'], section=self.edit_section).click()
        
    def test_NatpolicyTabBasicEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
