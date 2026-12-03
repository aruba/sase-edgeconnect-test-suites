import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_delete_route_policy_dns_traffic_is_not_tunnelized
]
class TestAVCDeleteRouteDNSPolicyTrafficIsNotTunnelized(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4190:Remove dns name entry which is pass optimized traffic,verify the domain traffic is not tunnelized
    Enter a domain name in the route policy to pass optimized traffic, remove dns name entry, verify the domain traffic is not matched and traffic isn't tunnelized
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Remove dns name entry from TGB')
        self.tgb['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_0385') + "/g' /etc/resolv.conf"))
        time.sleep(3)

        self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        #self.checkTcpdumpOnTG(True)
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def restoreDnsServerName(self):
        self.step.genStep('Restore dns name entry on TGB')
        self.tgb['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_0385') + "/g' /etc/resolv.conf"))

    def test_AVCDeleteRoutePolicyDNSTrafficIsNotTunnelized(self):
        self.systemVxoaAvcDomainTemp()
