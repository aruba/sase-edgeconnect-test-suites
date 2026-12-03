import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_acl_src_dst_domain_traffic_to_destination_tunnel
]
class TestAVCVlanAclSrcDstDomainTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27729: Vlan - ACL - Verify ACL(src and dst domain name) can be used to direct domain traffic to the Destination Tunnel
    # Enter a src and dst domain name, select VLan interface in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: jli
    """
    def init(self):
         self.isVLan = True

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add ACL %s on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
                sess.execute('access-list %s 10 permit matchstr vlan:lan0.%s,dst_dns:%s' % (self.acl_name, self.vlan_id, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
            else:
                self.step.genStep("Add ACL %s on appliance %s, set Domain with %s" % (self.acl_name, app, self.domain))
                sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name, self.domain))
                sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCVlanAclSrcDstDomainTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
