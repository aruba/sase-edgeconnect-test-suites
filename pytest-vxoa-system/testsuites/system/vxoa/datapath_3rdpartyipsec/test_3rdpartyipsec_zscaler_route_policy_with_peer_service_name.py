import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_zscaler_route_policy_with_peer_service_name
]
class Test3rdPartyIpsecZscalerRoutePolicyWithPeerServiceName(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42533: Create a tunnel using peer name; use peer/service name in route policy for Internet traffic; verify traffic goes over that tunnel.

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
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr either_dns:*baidu.com")
        self.spsessions[0].execute("route-map map1 10 set peer-balance %s if-down pass-through" % self.service[0])

    def test_3rdpartyipsec_zscaler_route_policy_with_peer_service_name(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
