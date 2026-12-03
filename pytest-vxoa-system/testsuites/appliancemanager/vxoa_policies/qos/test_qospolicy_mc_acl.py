import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_acl
]
class TestQoSPolicyMcAcl(VxoaPolicyMcAclTemp, unittest.TestCase):
    """
    sel-1231:Verify all operation about "ACL" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox acl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_acl']
        self.org_vals = ['Protocol ip']

    def getRestMc(self, pri):
        rest_data = self.page.parseQoSRest('no')['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]

    def test_qosPolicyMcAcl(self):
        self.vxoaPolicyMcAclTemp()
        
