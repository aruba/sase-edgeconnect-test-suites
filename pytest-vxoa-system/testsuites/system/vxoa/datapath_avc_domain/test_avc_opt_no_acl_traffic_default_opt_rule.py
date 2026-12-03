import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_no_acl_traffic_default_opt_rule
]
class TestAVCOptNoAclTrafficDefaultOptRule(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4318 : No ACL, set default opt rule for no accel, verify the domain traffic is accelerated, remove the ACL
    #Enter a domain name in the Opt policy to accelerate traffic, verify the domain traffic is accelerated, remove the rule, verify the trafffic isn't accelerated
    author: jli
    """

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr either_dns:%s' % self.domain)
            self.step.genStep('Set default opt rule')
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
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def after(self):
        self.step.genStep('Restore some settings to remove the opt')
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])
        if not self.beyond817: self.tcp_accel = 'No'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes', policy='Optimization'))

    def test_AVCOptNoAclTrafficDefaultOptRule(self):
        self.systemVxoaAvcDomainTemp()

