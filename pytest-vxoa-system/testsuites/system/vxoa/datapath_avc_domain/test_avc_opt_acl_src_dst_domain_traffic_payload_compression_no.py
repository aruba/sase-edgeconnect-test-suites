import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_acl_src_dst_domain_traffic_payload_compression_no
]
class TestAVCOptAclSrcDstDomainTrafficPayloadCompressionNo(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4335:ACL-Deselect Payload Compression, verify the domain traffic Payload compression
    #Enter a src and dst domain name in the ACL policy, use the ACL in a OPT policy, Deselect Payload Compression, verify the domain traffic Payload compression , check CLI, logs for errors
    author: jli
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCOptAclSrcDstDomainTrafficPayloadCompressionNo(self):
        self.systemVxoaAvcDomainTemp()
