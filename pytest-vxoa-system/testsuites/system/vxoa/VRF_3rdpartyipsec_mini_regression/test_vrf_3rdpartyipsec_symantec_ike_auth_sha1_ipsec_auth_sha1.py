import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_3rdpartyipsec_mini_regression,
    pytest.mark.test_vrf_3rdpartyipsec_symantec_ike_auth_sha1_ipsec_auth_sha1
]
class TestVRF3rdPartyIpsecSymantecIkeAuthSha1IpsecAuthSha1(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42414: Set IKE & IPSec "auth-algorithm" to SHA1; verify tunnel comes up & end to end traffic works thru tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_vrf_3rdpartyipsec_symantec_ike_auth_sha1_ipsec_auth_sha1(self):
        self.systemVxoa3rdPartyIpsecTemp()
