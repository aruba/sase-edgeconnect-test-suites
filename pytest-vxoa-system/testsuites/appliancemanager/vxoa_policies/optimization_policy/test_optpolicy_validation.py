import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyValidation
]
class TestOptPolicyValidation(VxoaPolicyRuleValidationTemp, unittest.TestCase):
    """
    Validations for map name, priority, ip/subnet, application, port, vlan fields.
    author: bdong
    """
    
    def init(self):
        self.page = Optimization()
        
    def test_optPolicyRuleValidation(self):
        self.vxoaPolicyRuleValidationTemp()

