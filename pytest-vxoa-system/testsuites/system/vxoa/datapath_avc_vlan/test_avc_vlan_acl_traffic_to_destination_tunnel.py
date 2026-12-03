import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_acl_traffic_to_destination_tunnel
]
class TestAVCVlanAclTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27673:Vlan - verify ACL can be used to direct domain traffic to the Destination Tunnel
    # Enter a domain name and VLan interface in the ACL policy, use the ACL in a route policy
    # verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
         self.isVLan = True

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s and interface lan0.%s" % (self.acl_name,app,self.domain, self.vlan_id))
                sess.execute('access-list %s 10 permit matchstr vlan:lan0.%s,either_dns:%s' % (self.acl_name, self.vlan_id, self.domain))
            else:
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s " % (self.acl_name,app,self.domain))
                sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name, self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
            time.sleep(3)

    def test_AVCVlanAclTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
