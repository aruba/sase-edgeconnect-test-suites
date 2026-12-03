import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_qos_traffic_to_specific_traffic_class
]
class TestAVCSaasQosTrafficToSpecificTrafficClass(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4556:Verify QOS can be used to classify the SaaS traffic to specific traffic class's per WAN QOS
    # Enter a dest SaaS names in 2 ACL policies, use the ACLs in seperate Qos policies to specify different traffic classes,
    # verify it can be used to classify the SaaS traffic to specific traffic class's per WAN QOS, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.saas_application_name2 = self.drive_data['saas_application_name'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]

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

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.wan_dscp_configured)
            sess.execute('qos-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('qos-map map1 20 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.wan_dscp_configured2)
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

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))

    def after(self):
        self.abortOpensslFlows()
        time.sleep(10)
        self.server_name = self.drive_data['server'][1]
        self.wan_dscp_configured = self.wan_dscp_configured2
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='yes', policy='QoS'))

    def test_AVCSaasQosTrafficToSpecificTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
