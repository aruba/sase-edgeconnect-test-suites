import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_switch_traffic_to_diff_tunnel
]
class TestAVCAclSwitchTrafficToDiffTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4132:Verify ACL can be used to switch the domain traffic to a different tunnel
    Pos: Enter a domain name in the ACL policy, use the ACL in a route policy, verify it can be used to switch the domain traffic to a different tunnel, check CLI, logs for errors
    author: xkong
    """
    #Create IPSec Tunnel between SP1 and SP2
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

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            tunnel_0 = self.tunnelName[0]
            tunnel_1 = self.tunnelName[1]
            if i != 0:
                tunnel_0 = self.tunnelName[2]
                tunnel_1 = self.tunnelName[3]
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down continue' % tunnel_0)
            sess.execute('route-map map1 20 match acl %s' % self.acl_name)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % tunnel_1)
        time.sleep(3)

    def after(self):
        self.step.genStep("Admin down tunnel %s and verify flow is redirected to next tunnel." % self.tunnelName[0])
        self.spsessions[0].execute("interface tunnel %s admin down" % self.tunnelName[0])
        time.sleep(5)
        # self.tgb['tgsess'].execute("openssl s_client -connect %s:%s " % (self.server_name, self.port))
        self.sendOpensslCommand()
        time.sleep(10)
        rest_data = [x for x in applianceGet(RestURL.FLOWS)['flows'] if x[3].lower()==self.app_definition_name.lower()][0]
        act_entry = [rest_data[3].lower(), rest_data[27]]
        exp_entry = [self.app_definition_name.lower(), self.tunnelName[1]]
        self.step.genInfo("Act entry: %s, exp entry: %s." % (act_entry, exp_entry))
        assert_equal(act_entry, exp_entry)

    def test_AVCAclSwitchTrafficToDiffTunnel(self):
        self.systemVxoaAvcDomainTemp()
