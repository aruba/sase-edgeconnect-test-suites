import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_route_policy_with_acl
]
class Test3rdPartyIpsecZscalerRoutePolicyWithAcl(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42517: Verify using ACL for IPSec traffic match works and traffic goes inside the tunnel.

    author: yizhang
    """
    def init(self):
        self.route_priority = '10'
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def addRoutePolicy(self):
        self.acl_name = genRandomChar("alphabet", 8)
        self.spsessions[0].execute("access-list %s 10 permit matchstr src_ip:%s/32" % (self.acl_name, self.tb_params['TG3-eth1']))
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match acl %s" % self.acl_name)
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % self.pt_tunnel[0])

    def test_3rdpartyipsec_zscaler_route_policy_with_acl(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("no access-list %s" % self.acl_name)
