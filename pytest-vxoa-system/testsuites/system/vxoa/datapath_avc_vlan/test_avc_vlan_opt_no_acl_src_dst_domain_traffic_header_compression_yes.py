import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_opt_no_acl_src_dst_domain_traffic_header_compression_yes
]
class TestAVCVlanOptNoAclSrcDstDomainTrafficHeaderCompressionYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27718: Vlan - No ACL - Opt - Src and Dst domain name - select IP Header Compression, verify the domain traffic header compression
    #Enter a src and dst domain name, select VLan interface in the OPT policy, select IP Header Compression, verify the domain traffic header compression , check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteOptPolicies(sess)
                self.step.genStep("Add Opt policy on appliance %s " % (app))
                sess.execute('opt-map map1 10 match matchstr vlan:lan0.%s,dst_dns:%s' % (self.vlan_id, self.domain))
                self.step.genStep('Enable IP Header Compression')
                sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header enable tcp enable')
            else:
                deleteOptPolicies(sess)
                self.step.genStep("Add Opt policy on appliance %s " % (app))
                sess.execute('opt-map map1 10 match matchstr dst_dns:%s' % self.domain)
                self.step.genStep('Enable IP Header Compression')
                sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header enable tcp enable')
        time.sleep(3)

    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s " % (app))
                sess.execute('route-map map1 10 match matchstr vlan:lan0.%s,dst_dns:%s' % (self.vlan_id, self.domain))
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
                sess.execute('route-map map1 20 match matchstr application:dns')
                sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
            else:
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s " % (app))
                sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
                sess.execute('route-map map1 20 match matchstr application:dns')
                sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCVlanOptNoAclSrcDstDomainTrafficHeaderCompressionYes(self):
        self.systemVxoaAvcDomainTemp()
