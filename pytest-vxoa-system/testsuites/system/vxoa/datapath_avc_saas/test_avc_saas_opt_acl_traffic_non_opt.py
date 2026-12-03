import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_acl_traffic_non_opt
]
class TestAVCSaasOptAclTrafficNonOpt(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4527:Set non-opt to verify the domain traffic is not accelerated
    #Enter a dest SaaS name in the ACL policy, use the ACL in a Opt policy,  verify it can control the SaaS traffic opt and non-opt per Opt policies, logs for errors
    author: jli
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name, self.saas_application_name))
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Set default opt rule to check whether traffic is accelerated or not')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10', other_app='yes', policy='Optimization'))

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)

        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Disable options of payload, header and tcp to check whether traffic is accelerated or not')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload disable header disable tcp disable')
        time.sleep(3)

        self.header_compression = 'No'
        self.payload_compression = 'No'
        self.tcp_accel = 'No'
        self.tcp_accel_configured = 'No'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10', other_app='yes', policy='Optimization'))

    def test_AVCSaasOptAclTrafficNonOpt(self):
        self.systemVxoaAvcDomainTemp()
