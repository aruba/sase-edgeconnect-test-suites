import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_with_interface_protocol_port_app_match
]
class TestAVCRoutePolicyWithInterfaceProtocolPortAppMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4186:Route policy,use:Application, Interface, Protocol, Port,verify match
    # Pos: Enter a domain name in the route policy, also enter dialog fields: Application, Interface, Protocol, Port, verify match, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr application:%s,protocol:tcp,vlan:lan0,either_dns:%s' % (self.app_definition_name, self.domain))
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCRoutePolicyWithInterfaceProtocolPortAppMatch(self):
        self.systemVxoaAvcDomainTemp()
