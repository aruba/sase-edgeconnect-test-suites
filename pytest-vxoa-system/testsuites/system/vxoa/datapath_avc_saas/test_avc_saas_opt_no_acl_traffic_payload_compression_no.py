import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_no_acl_traffic_payload_compression_no
]
class TestAVCSaasOptNoAclTrafficPayloadCompressionNo(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4534:Deselect Payload Compression, verify the SaaS traffic Payload compression
    #Enter a dest SaaS application name in the OPT policy, Deselect Payload Compression, verify the SaaS traffic Payload compression, check CLI, logs for errors
    author: jli
    """
    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            self.step.genStep('Disable Payload Compression')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header enable tcp enable')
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
        self.payload_compression = 'No'
        self.header_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='Optimization'))

    def test_AVCSaasOptNoAclTrafficPayloadCompressionNo(self):
        self.systemVxoaAvcDomainTemp()
