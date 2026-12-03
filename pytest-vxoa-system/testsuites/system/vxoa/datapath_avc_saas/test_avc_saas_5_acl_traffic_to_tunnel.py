import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_5_acl_traffic_to_tunnel
]
class TestAVCSaas5AclTrafficToTunnel(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4562:Verify ACL(5 dest SaaS application names)can be used to direct flows of SaaS traffic to a tunnel
    # Enter 5 dest SaaS application names in the ACL policy, use the ACL in a route policy, verify it can be used to direct flows of SaaS traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name_2 = genRandomChar("alphabet", 8)
        self.acl_name_3 = genRandomChar("alphabet", 8)
        self.acl_name_4 = genRandomChar("alphabet", 8)
        self.acl_name_5 = genRandomChar("alphabet", 8)

        self.acl_name_list = [self.acl_name, self.acl_name_2, self.acl_name_3, self.acl_name_4, self.acl_name_5]

        # Enable 5 SaaS applications[Office365,Sway,Taleo,Zendesk,Parature]
        self.saas_App_name_list = self.drive_data['saas_application_name']

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            for j in range(5):
               self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name_list[j], app))
               sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name_list[j], self.saas_App_name_list[j]))
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            map_count = 10
            for j in range(5):
                sess.execute('route-map map1 %s match acl %s' % (map_count, self.acl_name_list[j]))
                sess.execute('route-map map1 %s set tunnel %s if-down pass-through' % (map_count, self.tunnelName[i]))
                map_count = map_count + 10
        time.sleep(3)

    def after(self):
        if compareApplianceVersion(self.spsessions[0], '9.5.2'):
            priority = "Enforce Return Path"
            for i in range(4):
                self.abortOpensslFlows()
                time.sleep(10)
                self.server_name = self.drive_data['server'][i + 1]
                assert_true(self.verifyFlowsDetailsPolicySection(priority= str(priority),other_app='yes'))
                #priority = priority + 10

    def test_AVCSaas5AclTrafficToTunnel(self):
        self.systemVxoaAvcDomainTemp()
