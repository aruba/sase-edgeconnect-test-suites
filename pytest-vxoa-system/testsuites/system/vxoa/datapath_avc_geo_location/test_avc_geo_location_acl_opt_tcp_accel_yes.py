import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_acl_opt_tcp_accel_yes
]
class TestAVCGeoLocationAclOptTcpAccelYes(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4439:Select TCP Accel, verify the location traffic is accelerated
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a OPT policy, Select TCP Accel, verify the location traffic is accelerated, check CLI, logs for errors
    author: jli
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name, self.geo_location))
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Enable TCP Accel')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header disable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.tcp_accel = 'Yes'
        self.tcp_accel_configured = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCGeoLocationAclOptTcpAccelYes(self):
        self.systemVxoaAvcDomainTemp()
