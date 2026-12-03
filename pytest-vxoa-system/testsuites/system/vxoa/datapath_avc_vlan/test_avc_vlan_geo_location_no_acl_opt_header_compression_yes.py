import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_vlan_geo_location_no_acl_opt_header_compression_yes
]
class TestAVCVlanGeoLocationNoAclOptHeaderCompressionYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27814:Vlan - Opt - No ACL-Select IP Header Compression, verify the location traffic header compression
    #Enter a dest GEO Location name and VLan interface in the Opt policy dialog, Select IP Header Compression,
    #verify the location traffic header compression , check CLI, logs for errors
    author: xkong
    """
    def init(self):
         self.isVLan = True

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            deleteOptPolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add Opt policy with interface vlan:lan0.%s on appliance %s " % (self.vlan_id, app))
                sess.execute('opt-map map1 10 match matchstr vlan:lan0.%s,dst_geo:"%s"' % (self.vlan_id, self.geo_location))
            else:
                self.step.genStep("Add Opt policy on appliance %s " % (app))
                sess.execute('opt-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            self.step.genStep('Enable IP Header Compression')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header enable tcp enable')
        time.sleep(3)

    def configRoutePolicy(self):
        # Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCVlanGeoLocationNoAclOptHeaderCompressionYes(self):
        self.systemVxoaAvcDomainTemp()
