import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_port_ip_subnet
]
class TestQosPolicyMcIpSubnet(VxoaPolicyMcIpSubnetTemp, unittest.TestCase):
    """
    sel-1230:Verify all operation about "IP/Subnet" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self):
        rest_data = self.page.parseQoSRest('no')['map1']
        self.rest_mc = rest_data[0][1]
    
    def test_qosPolicyMcIpSubnet(self):
        self.vxoaPolicyMcIpSubnetTemp()
