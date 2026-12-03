import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_traffic_payload_compression_no
]
class TestAVCSaasOptTrafficPayloadCompressionNo(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4523:Deselect Payload Compression, verify the SaaS traffic Payload compression
    #Enter a dest SaaS application name in the ACL policy, use the ACL in a OPT policy, Deselect Payload Compression, verify the SaaS traffic Payload compression , check CLI, logs for errors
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
            self.step.genStep('Disable Payload Compression')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header disable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.payload_compression = 'No'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='Optimization'))

    def test_AVCSaasOptTrafficPayloadCompressionNo(self):
        self.systemVxoaAvcDomainTemp()
