import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_with_wrong_interface_protocol_port_app_no_match
]
class TestAVCRoutePolicyWithWrongInterfaceProtocolPortAppMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4187:Route policy,use:Application, Protocol, Port, enter a wrong Interface,verify no match
    # Neg: Enter a domain name in the route policy correct dialog fields: Application, Protocol, Port, enter a wrong Interface, verify no match, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][0 if self.beyond817 else 1]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr application:%s,protocol:tcp,vlan:wan2,either_port:%s,either_dns:%s' % (self.app_definition_name,self.port,self.domain))
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)
    
    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCRoutePolicyWithWrongInterfaceProtocolPortAppMatch(self):
        self.systemVxoaAvcDomainTemp()
