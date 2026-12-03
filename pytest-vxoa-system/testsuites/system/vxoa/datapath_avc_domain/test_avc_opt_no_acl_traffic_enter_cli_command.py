import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_no_acl_traffic_enter_cli_command
]
class TestAVCOptNoAclTrafficEnterCliCommand(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4322:No ACL, Enter the CLI commands
    #Enter the CLI commands: "opt-map map1 10 comment "test opt", "opt-map map1 10 match matchstr protocol:tcp,vlan:lan0,src_ip:<redacted-ip>/32,src_port:0,dst_port:443,either_dns:*python*","opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable", verify on the Web UI
    author: jli
    """

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteOptPolicies(sess)
                self.step.genStep("Add Opt policy on appliance %s " % (app))
                sess.execute('opt-map map1 10 comment "test opt"')
                sess.execute('opt-map map1 10 match matchstr either_dns:%s' % self.domain)
                sess.execute(('opt-map map1 10 match matchstr protocol:tcp,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_port:%s,either_dns:%s') % (self.tgb_src_ip, self.port, self.domain))
                sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
            else:
                deleteOptPolicies(sess)
                self.step.genStep("Add Opt policy on appliance %s " % (app))
                sess.execute('opt-map map1 10 comment "test opt"')
                sess.execute('opt-map map1 10 match matchstr either_dns:%s' % self.domain)
                sess.execute(('opt-map map1 10 match matchstr protocol:tcp,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,src_port:%s,either_dns:%s') % (self.tgb_src_ip, self.port, self.domain))
                sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)


    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCOptNoAclTrafficEnterCliCommand(self):
        self.systemVxoaAvcDomainTemp()

