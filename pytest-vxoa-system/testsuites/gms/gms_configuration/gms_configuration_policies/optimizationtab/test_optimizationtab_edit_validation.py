import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_validation
]
class TestOptimizationTabEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for Optimization Policies tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = OptimizationTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_policy'].items()) + list(self.report.be.el['vxoa_conf_opt'].items()))
        
    def test_OptimizationTabEditValidation(self):
        self.gmsEditPolicyValidationTemp()
