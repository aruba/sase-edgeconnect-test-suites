import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_src_dst_domain_traffic_to_destination_tunnel
]
class TestAVCAclSrcDstDomainTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4271:Verify ACL(src and dst domain name) can be used to direct domain traffic to the Destination Tunnel
    # Pos: Enter a src and dst domain name in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add ACL %s on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCAclSrcDstDomainTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
