import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_opt_traffic_header_compression_yes
]
class TestAVCVlanOptTrafficHeaderCompressionYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27714:Vlan - ACL - Opt - Select IP Header Compression, verify the domain traffic header compression
    #:Enter a domain name and VLan interface in the ACL policy, use the ACL in a OPT policy, Select IP Header Compression,
    # verify the domain traffic header compression in the flow details, check CLI, logs for errors
    author: xkong
    """
    def init(self):
         self.isVLan = True

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s and interface lan0.%s" % (self.acl_name,app,self.domain, self.vlan_id))
                sess.execute('access-list %s 10 permit matchstr vlan:lan0.%s,either_dns:%s' % (self.acl_name, self.vlan_id, self.domain))
            else:
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s " % (self.acl_name,app,self.domain))
                sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name, self.domain))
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

    def test_AVCVlanOptTrafficHeaderCompressionYes(self):
        self.systemVxoaAvcDomainTemp()
