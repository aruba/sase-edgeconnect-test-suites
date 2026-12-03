import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_saas_avc_opt_traffic_header_compression_no
]
class TestSAASAVCOptTrafficHeaderCompressionNo(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4519:Deselect IP Header Compression, verify the SaaS traffic header compression
    #Enter a dest SaaS application name in the ACL policy, use the ACL in a OPT policy, Deselect IP Header Compression, verify the SaaS traffic header compression, check CLI, logs for errors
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
            self.step.genStep('Disable IP Header Compression')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header disable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'No'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='Optimization'))

    def test_AVCSAASOptTrafficHeaderCompressionNo(self):
        self.systemVxoaAvcDomainTemp()
