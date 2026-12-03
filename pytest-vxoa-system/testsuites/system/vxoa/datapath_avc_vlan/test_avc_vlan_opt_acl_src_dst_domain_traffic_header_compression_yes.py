import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_opt_acl_src_dst_domain_traffic_header_compression_yes
]
class TestAVCVlanOptAclSrcDstDomainTrafficHeaderCompressionYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27706: Vlan - ACL - Opt - Src and Dst domain name - Select IP Header Compression, verify the domain traffic header compression
    #Enter a src and dst domain name, select VLan interface in the ACL policy, use the ACL in a OPT policy, Select IP Header Compression, verify the domain traffic header compression , check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s and interface lan0.%s " % (self.acl_name,app,self.domain, self.vlan_id))
                sess.execute('access-list %s 10 permit matchstr vlan:lan0.%s,dst_dns:%s' % (self.acl_name, self.vlan_id, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
            else:
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s " % (self.acl_name,app,self.domain))
                sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Enable IP Header Compression')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header enable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCVlanOptAclSrcDstDomainTrafficHeaderCompressionYes(self):
        self.systemVxoaAvcDomainTemp()
