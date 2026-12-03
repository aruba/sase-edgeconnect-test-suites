import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_no_acl_traffic_remove_acl
]
class TestAVCSaasOptNoAclTrafficRemoveAcl(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4529:Set default opt rule to verify the domain traffic is accelerated, then remove the opt
    #Enter dest SaaS name in the Opt policy to accelerate traffic, verify the SaaS traffic is accelerated, remove the opt, verify the trafffic isn't accelerated
    author: jli
    """
    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            self.step.genStep('Set default opt rule to check whether traffic is accelerated or not')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10', other_app='yes', policy='Optimization'))

    def after(self):
        self.step.genStep('Restore some settings to remove the ACL')
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.tcp_accel = 'No'
        if self.beyond819:
            self.header_compression = 'No'
            self.payload_compression = 'No'

        else:
            self.header_compression = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default', other_app='no', policy='Optimization'))

    def test_AVCSaasOptNoAclTrafficRemoveAcl(self):
        self.systemVxoaAvcDomainTemp()
