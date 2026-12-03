import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_no_acl_traffic_tcp_accel_no
]
class TestAVCSaasOptNoAclTrafficTcpAccelNo(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4532:Deselect TCP Accel, verify the SaaS traffic is not accelerated
    #Enter a dest SaaS application name in the OPT policy, Deselect TCP Accel, verify the SaaS traffic is not accelerated, check CLI, logs for errors
    author: jli
    """

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Add Opt policy on appliance %s " % (app))
            sess.execute('opt-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            self.step.genStep('Disable TCP Accel')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header disable tcp disable')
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
        self.tcp_accel = 'No'
        self.tcp_accel_configured = 'No'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='Optimization'))

    def test_AVCSaasOptNoAclTrafficTcpAccelNo(self):
        self.systemVxoaAvcDomainTemp()

