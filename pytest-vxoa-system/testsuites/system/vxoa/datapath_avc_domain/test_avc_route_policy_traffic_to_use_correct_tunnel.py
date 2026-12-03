import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_traffic_to_use_correct_tunnel
]
class TestAVCRoutePolicyTrafficToUseCorrectTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4516:Create a 2nd lower priority RP rule not using an ACL using another tunnel
    #Enter a domain name in the ACL policy, use the ACL in a route policy, create a 2nd lower priority RP rule not using an ACL using another tunnel, verify non domain traffic uses correct tunnel
    author: jli
    """

    def createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create two tunnels on appliance A and B.')
        tunnel_names = ['a2bwan0', 'a2bwan1', 'b2awan0', 'b2awan1']
        tunnels_info = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2bwan0', self.spa_wan0, self.spb_wan0],
            ['a2bwan1', self.spa_wan1, self.spb_wan1],
            ['b2awan0', self.spb_wan0, self.spa_wan0],
            ['b2awan1', self.spb_wan1, self.spa_wan1]
        ]
        for i in range(2):
            self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (
                tunnels_info[i][0], tunnels_info[i][1], tunnels_info[i][2]))
            self.spsessions[0].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnels_info[i][0])
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnels_info[i][0])
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnels_info[i][0])

        for i in range(2, 4):
            self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (
                tunnels_info[i][0], tunnels_info[i][1], tunnels_info[i][2]))
            self.spsessions[1].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnels_info[i][0])
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnels_info[i][0])
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnels_info[i][0])
        return tunnel_names

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        self.tunnelName = [[self.tunnelName[0],self.tunnelName[1]],[self.tunnelName[2],self.tunnelName[3]]]
        self.step.genInfo("tunnelname table %s" % self.tunnelName)
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            self.step.genInfo("tunnel name is %s" % self.tunnelName[i][0])
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i][0])
            sess.execute('route-map map1 20 match matchstr any')
            self.step.genInfo("tunnel name is %s" % self.tunnelName[i][1])
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i][1])
        time.sleep(3)

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.step.genStep("Send flow with ACL to test whether the flow go through the correct tunnel")
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no'))

    def verifyFlowTable(self):
        self.step.genStep('Check the flow details on appliance A')
        flow = self.getFlows([3,9,16,27],other_app='no',ports=self.port)
        self.step.genInfo('Flow table: %s' % flow)
        actual_flow = flow[0][3]
        if self.server_name == 'login.microsoftonline.com':
            expect_flow = self.tunnelName[0][0]
        else:
            expect_flow = self.tunnelName[0][1]
        self.step.genInfo("Actual tunnel: %s. Expected tunnel: %s" % (actual_flow, expect_flow))
        assert_equal(actual_flow, expect_flow)

    def after(self):
        self.abortOpensslFlows()
        time.sleep(10)
        self.server_name = self.drive_data['baidu_server'][0]
        self.step.genStep("Send flow without ACL to test whether the flow go through the correct tunnel")
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20', other_app='no'))
        self.verifyFlowTable()

    def test_AVCRoutePolicyTrafficToUseCorrectTunnel(self):
        self.systemVxoaAvcDomainTemp()
