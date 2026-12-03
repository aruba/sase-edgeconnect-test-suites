import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_DSCP
]
class TestRoutePolicyMcDSCP(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    Sel-1195:Verify all operation about "DSCP" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox dscp']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.def_val = 'any'
        self.org_vals = ['Match Everything']
        self.rest_all_values = ['any', 'be', 'af11', 'af12', 'af13', 'af21', 'af22', 'af23', 'af31', 'af32', 'af33', 'af41', 'af42', 'af43', 'cs1', 'cs2', 'cs3', 'cs4', 'cs5', 'cs6', 'cs7', 'ef', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31', '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', '42', '43', '44', '45', '46', '47', '48', '49', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63']
        self.sel_vals = [random.choice(self.rest_all_values), random.choice(self.rest_all_values), random.choice(self.rest_all_values)]
        
    def test_routePolicyMcDSCP(self):
        self.vxoaPolicyMcSelectTemp()
