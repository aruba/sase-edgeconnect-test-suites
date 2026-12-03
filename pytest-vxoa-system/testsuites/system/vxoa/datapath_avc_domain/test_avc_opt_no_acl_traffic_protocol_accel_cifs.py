import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_no_acl_traffic_protocol_accel_cifs,
    pytest.mark.skip()
]
class TestAVCOptNoAclTrafficProtocolAccelCifs(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4313:No ACL, Select Protocol Accel cifs, verify the domain traffic is accelerated
    #Enter a domain name in the OPT policy, Select Protocol Accel cifs, verify the domain traffic is accelerated in the flow details, check CLI, logs for errors
    author: jli
    """

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr either_dns:%s' % self.domain)
            self.step.genStep('Select Protocol Accel cifs in Opt Policy')
            sess.execute('opt-map map1 10 set protocol-specific cifs network-memory balanced payload disable header disable tcp enable')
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
        self.cifs_accele = "Yes"
        self.cifs_accele_configured = "Yes"
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCOptNoAclTrafficProtocolAccelCifs(self):
        self.systemVxoaAvcDomainTemp()

