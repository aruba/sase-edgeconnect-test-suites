import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_acl_traffic_to_specific_traffic_class
]
class TestAVCSaasAclTrafficToSpecificTrafficClass(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4543:Change a dest Saas app name, verify ACL can be used to direct SaaS traffic to an tunnel
    # Change a dest SaaS application name in the ACL policy, use the ACL in a route policy, verify it can be used to direct SaaS traffic to an tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.saas_application_name2 = self.drive_data['saas_application_name'][1]
        # Enable SaaS application['Office365','Sway']
        self.saas_App_name_list = self.drive_data['saas_application_name'][:2]

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name,app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name,self.saas_application_name))
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name2,app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name2,self.saas_application_name2))
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        time.sleep(10)
        self.server_name = self.drive_data['server'][1]
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='yes'))

    def test_AVCSaasAclTrafficToSpecificTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
