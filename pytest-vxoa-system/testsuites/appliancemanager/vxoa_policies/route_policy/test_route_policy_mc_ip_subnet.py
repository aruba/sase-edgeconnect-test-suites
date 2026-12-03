import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.testRoutePolicyMcIpSubnet
]
class TestRoutePolicyMcIpSubnet(VxoaPolicyMcIpSubnetTemp, unittest.TestCase):
    """
    Sel-1196:Verify all operation about "IP/Subnet" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
    
    def test_RoutePolicyMcIpSubnet(self):
        self.vxoaPolicyMcIpSubnetTemp()
