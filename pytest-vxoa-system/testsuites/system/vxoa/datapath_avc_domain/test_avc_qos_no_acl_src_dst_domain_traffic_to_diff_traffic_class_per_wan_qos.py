import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_no_acl_src_dst_domain_traffic_to_diff_traffic_class_per_wan_qos
]
class TestAVCQosNoAclSrcDstDomainTrafficToDiffTrafficClassPerWanQos(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4373:No ACL, verify QOS(src&dst) can be used to classify the domain traffic to different traffic class
    #Enter a src and dst domain names in 2 Qos policies to specify different traffic classes, verify it can be used to classify the domain traffic to specific traffic class's per WAN QOS,logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.domain_baidu = self.drive_data['domain'][1]
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.lan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep('Add QOS policy on appliance %s, set Domain with %s' % (app, self.domain))
            sess.execute('qos-map map1 10 match matchstr dst_dns:%s' % self.domain)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' %(self.lan_dscp_configured, self.wan_dscp_configured))

            self.step.genStep('Add QOS policy on appliance %s, set Domain with %s' % (app, self.domain_baidu))
            sess.execute('qos-map map1 20 match matchstr dst_dns:%s' % self.domain_baidu)
            sess.execute('qos-map map1 20 set traffic-class 2 lan-qos %s wan-qos %s' %(self.lan_dscp_configured2, self.wan_dscp_configured2))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr dst_dns:%s' % self.domain_baidu)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 30 match matchstr application:dns')
            sess.execute('route-map map1 30 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

        self.server_name = self.drive_data['baidu_server'][0]
        self.traffic_class_number = '2'
        self.lan_dscp_configured = self.lan_dscp_configured2
        self.wan_dscp_configured = self.wan_dscp_configured2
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

    def test_AVCQosNoAclSrcDstDomainTrafficToDiffTrafficClassPerWanQos(self):
        self.systemVxoaAvcDomainTemp()

