import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_acl_traffic_to_passthrough_shapped
]
class TestAVCSaasAclTrafficToPassthroughShapped(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4522:Verify ACL can be used to direct SaaS traffic to Passthrough Shapped
    #Enter a dest SaaS application name in the ACL policy, use the ACL in a route policy, verify it can be used to direct SaaS traffic Passthrough Shapped, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        if self.beyond9112:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        else:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name,app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name, self.saas_application_name))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance A.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[0].execute('route-map map1 10 match acl %s' % self.acl_name)
        self.spsessions[0].execute('route-map map1 10 set pass-through shaped')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no'))

    def test_AVCSaasAclTrafficToPassthroughShapped(self):
        self.systemVxoaAvcDomainTemp()
