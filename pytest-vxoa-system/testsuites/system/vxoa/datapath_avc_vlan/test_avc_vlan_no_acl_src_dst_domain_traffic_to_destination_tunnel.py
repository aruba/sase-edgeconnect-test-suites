import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_no_acl_src_dst_domain_traffic_to_destination_tunnel
]
class TestAVCVlanNoAclSrcDstDomainTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27730: Vlan -No ACL - Verify (src and dst domain name) can be used to direct domain traffic to the Destination Tunnel
    #Enter a src and dst domain name, select VLan interface in the route policy, verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configRoutePolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s" % app)
                sess.execute('route-map map1 10 match matchstr vlan:lan0.%s,dst_dns:%s' % (self.vlan_id, self.domain))
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
                sess.execute('route-map map1 20 match matchstr application:dns')
                sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
            else:
                deleteRoutePolicies(sess)
                self.step.genStep("Add route policy on appliance %s" % app)
                sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
                sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
                sess.execute('route-map map1 20 match matchstr application:dns')
                sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCVlanNoAclSrcDstDomainTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
