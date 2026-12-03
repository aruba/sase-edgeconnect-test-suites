import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_edit_validation
]
class TestNatpolicyTabBasicEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for NAT Policies - Basic tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = NatpolicyTab(True)
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_policy'].items()) + list(self.report.be.el['vxoa_conf_nat_policy'].items()))
    
    def extra(self):
        self.report.be.icon(attr=self.report.vel['icon adv_btn'], section=self.edit_section).click()
    
    def test_NatpolicyTabBasicEditValidation(self):
        self.gmsEditPolicyValidationTemp()
