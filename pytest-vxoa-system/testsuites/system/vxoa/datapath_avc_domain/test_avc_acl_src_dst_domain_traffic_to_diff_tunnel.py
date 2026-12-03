import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_src_dst_domain_traffic_to_diff_tunnel
]
class TestAVCAclSrcDstDomainTrafficToDiffTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4278:Change src and dst domain name,verify ACL can be used to direct domain traffic to a different tunnel
    # Change a src and dst domain names in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to a different tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.domain_baidu = self.drive_data['domain'][1]

     #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        spa_wan0 = self.tb_para['SP1_APPIP']
        spb_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spb_wan1 = self.tb_para['SP4_APPIP']
        interfacesPairs = [[spa_wan0, spb_wan0],[spa_wan1, spb_wan1]]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create two tunnels on appliance A and B.')
        tunnel_names = []
        int_pairs = interfacesPairs
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                tunnel_names.append(tunnel_name)
                sess.execute("interface tunnel %s create %s %s" % (tunnel_name, local_ip, remote_ip))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
        return tunnel_names

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)

            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name2,app,self.domain_baidu))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name2,self.domain_baidu))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name2)
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            tunnel_0 = self.tunnelName[0]
            tunnel_1 = self.tunnelName[1]
            if i != 0:
                tunnel_0 = self.tunnelName[2]
                tunnel_1 = self.tunnelName[3]
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % tunnel_0)
            sess.execute('route-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % tunnel_1)
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        time.sleep(10)
        self.server_name = self.drive_data['baidu_server'][0]
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no'))

        self.step.genStep('Verify ACL %s can be used to direct domain traffic to tunnel %s' % (self.acl_name2, self.tunnelName[1]))
        loops = 0
        actual_flow = None
        while loops < 10:
            self.sendOpensslCommand()
            time.sleep(3)
            flow = self.getFlows([3,9,16,27],other_app='no',ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            if len(flow) > 0:
                actual_flow = flow[0][3]
                break
            else:
                loops = loops + 1
                self.abortOpensslFlows()
                time.sleep(2)

        expect_flow = self.tunnelName[1]
        self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow, expect_flow))
        assert_equal(actual_flow, expect_flow)

    def test_AVCAclSrcDstDomainTrafficToDiffTunnel(self):
        self.systemVxoaAvcDomainTemp()

