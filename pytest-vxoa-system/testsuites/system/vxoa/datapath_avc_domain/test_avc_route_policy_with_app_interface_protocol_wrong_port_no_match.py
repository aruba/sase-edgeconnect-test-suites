import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_with_app_interface_protocol_wrong_port_no_match
]
class TestAVCRoutePolicyWithAppInterfaceProtocolWrongPortNoMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4188:Route policy,use:Application, interface, Protocol, enter a wrong port number,verify no match
    Neg: Enter a domain name in the route policy, correct dialog fields: Application, interface, Protocol, enter a wrong port number, verify no match, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][0 if self.beyond817 else 1]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr protocol:tcp,vlan:lan0,either_port:444,either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)
    
    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCRoutePolicyWithAppInterfaceProtocolWrongPortNoMatch(self):
        self.systemVxoaAvcDomainTemp()
