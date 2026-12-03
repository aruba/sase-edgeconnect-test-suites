import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_edit_validation
]
class TestRoutePolicyTabEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for Route Policies tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_route_policy'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))
        
    def test_RoutePolicyTabEditValidation(self):
        self.gmsEditPolicyValidationTemp()
