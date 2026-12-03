import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_route_policy_traffic_to_destination_tunnel
]
class TestAVCVlanRoutePolicyTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27691:Vlan - verify route policy can be used to direct domain traffic to the Destination Tunnel
    # Enter a domain name and VLan interface in the route policy,
    # verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
         self.isVLan = True

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add route policy on appliance %s, set Domain with %s and interface lan0.%s" % (app, self.domain, self.vlan_id))
                sess.execute('route-map map1 10 match matchstr vlan:lan0.%s,either_dns:%s' % (self.vlan_id, self.domain))
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            else:
                self.step.genStep("Add route policy on appliance %s, set Domain with %s " % (app,self.domain))
                sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCVlanRoutePolicyTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
