import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_src_dst_domain_traffic_to_diff_traffic_class_one_domain
]
class TestAVCQosSrcDstDomainTrafficToDiffTrafficClassOneDomain(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4512:Verify QOS(1 src&dst) can be used to classify the domain traffic to different traffic classes
    # Enter a src and dst domain names in 2 ACL policies, use the ACLs in seperate Qos policies to specify different traffic classes,
    # verify it can be used to classify the domain traffic to specific traffic class's per WAN QOS, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.lan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)

            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name2,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name2,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name2)
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' %(self.lan_dscp_configured, self.wan_dscp_configured))
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name2, app))
            sess.execute('qos-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('qos-map map1 20 set traffic-class 2 lan-qos %s wan-qos %s' %(self.lan_dscp_configured2, self.wan_dscp_configured2))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def after(self):
       self.abortOpensslFlows()
       time.sleep(5)
       for i,spsession in enumerate(self.spsessions):
           app = 'A'
           if i != 0:app = 'B'
           self.step.genStep('Delete ACL %s policy on appliance %s' % (self.acl_name,app))
           spsession.execute("no qos-map map1 10")
           spsession.execute("no route-map map1 10")
           spsession.execute("no access-list %s" % self.acl_name)
       self.traffic_class_number = '2'
       self.lan_dscp_configured = self.lan_dscp_configured2
       self.wan_dscp_configured = self.wan_dscp_configured2
       assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no', policy='QoS'))

    def test_AVCQosSrcDstDomainTrafficToDiffTrafficClassOneDomain(self):
        self.systemVxoaAvcDomainTemp()

