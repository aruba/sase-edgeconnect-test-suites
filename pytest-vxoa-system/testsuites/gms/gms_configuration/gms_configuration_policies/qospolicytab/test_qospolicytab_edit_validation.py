import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_edit_validation
]
class TestQosPolicyTabEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for QoS Policies tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = QosTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_policy'].items()) + list(self.report.be.el['vxoa_conf_qos'].items()))
        
    def test_QosPolicyTabEditValidation(self):
        self.gmsEditPolicyValidationTemp()
