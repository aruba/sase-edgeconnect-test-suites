import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_validation
]
class TestQosPolicyValidation(VxoaPolicyRuleValidationTemp, unittest.TestCase):
    """
    Verify Priority, Source/Subnet, Destination/Subnet, Port and VLAN Validations -- QoS Policy
    author: rwei
    """
    def init(self):
        self.page = QoS()
        
    def test_QosPolicyValidation(self):
        self.vxoaPolicyRuleValidationTemp()
