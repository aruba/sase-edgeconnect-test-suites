import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_validation
]
class TestRoutePolicyValidation(VxoaPolicyRuleValidationTemp, unittest.TestCase):
    """
    Verify Priority, Source/Subnet, Destination/Subnet, Port and VLAN Validations -- Route Policy
    author: bdong
    """
    def init(self):
        self.page = Route()
        
    def test_routePolicyRuleValidation(self):
        self.vxoaPolicyRuleValidationTemp()
