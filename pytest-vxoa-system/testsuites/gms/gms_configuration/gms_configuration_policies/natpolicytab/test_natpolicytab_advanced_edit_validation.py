import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_edit_validation
]
class TestNatpolicyTabAdvancedEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for NAT Policies - Advanced tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_policy'].items()) + list(self.report.be.el['vxoa_conf_nat_policy'].items()))
    
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()
    
    def test_NatpolicyTabAdvancedEditValidation(self):
        self.gmsEditPolicyValidationTemp()
