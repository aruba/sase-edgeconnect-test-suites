import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_no_acl_with_application_traffic_to_diff_traffic_class
]
class TestAVCQosNoAclWithApplicationTrafficToDiffTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4511:Verify Qos(diff traffic class) can be used to classify the domain traffic to specific traffic class
    #Enter domain names in 2 Qos policy rules with their application (http and https) to specify different traffic classes(realtime:2, encrypted: 5),
    #verify it can be used to classify the domain traffic to specific traffic class in the flow details, logs for errors
    author: xkong
    """
    def init(self):
        self.domain2 = self.drive_data['domain'][1]
        self.traffic_class_number = '2'

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep('Add QOS policy on appliance %s, set Domain with %s' % (app, self.domain))
            sess.execute('qos-map map1 10 match matchstr dst_dns:%s' % self.domain)
            sess.execute('qos-map map1 10 set traffic-class 2 lan-qos trust-lan wan-qos trust-lan')

            self.step.genStep('Add QOS policy on appliance %s, set Domain with %s' % (app, self.domain2))
            sess.execute('qos-map map1 20 match matchstr dst_dns:%s' % self.domain2)
            sess.execute('qos-map map1 20 set traffic-class 5 lan-qos trust-lan wan-qos trust-lan' )
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr dst_dns:%s' % self.domain2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 30 match matchstr application:dns')
            sess.execute('route-map map1 30 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

        self.server_name = self.drive_data['baidu_server'][0]
        self.traffic_class_number = '5'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no', policy='QoS'))

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        serverName = self.drive_data['server'][0] #login.microsoftonline.com
        self.step.genInfo("Using command:openssl s_client -connect %s:%s > /dev/null &" % (serverName, self.port))
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /dev/null &" % (serverName, self.port))
        server_name2 = self.drive_data['baidu_server'][0]
        self.step.genInfo("Using command:openssl s_client -connect %s:%s > /dev/null &" % (server_name2, self.port))
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /dev/null &" % (server_name2, self.port))
        time.sleep(3)

    def test_AVCQosNoAclWithApplicationTrafficToDiffTrafficClass(self):
        self.systemVxoaAvcDomainTemp()

