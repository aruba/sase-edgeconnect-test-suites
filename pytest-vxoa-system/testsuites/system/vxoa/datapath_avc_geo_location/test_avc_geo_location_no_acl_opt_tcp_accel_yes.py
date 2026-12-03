import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_no_acl_opt_tcp_accel_yes
]
class TestAVCGeoLocationNoAclOptTcpAccelYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4478 : No ACL-Select TCP Accel, verify the location traffic is accelerated
    #Enter a dest GEO Location name in the Opt policy dialog, Select TCP Accel, verify the location traffic is accelerated , check CLI, logs for errors
    author: jli

    """

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            self.step.genStep('Enable TCP Accel')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header disable tcp enable')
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
        self.tcp_accel = 'Yes'
        self.tcp_accel_configured = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCGeoLocationNoAclOptTcpAccelYes(self):
        self.systemVxoaAvcDomainTemp()
