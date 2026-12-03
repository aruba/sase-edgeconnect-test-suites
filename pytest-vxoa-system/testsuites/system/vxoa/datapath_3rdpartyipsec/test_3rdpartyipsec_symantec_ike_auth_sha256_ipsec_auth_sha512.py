import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_auth_sha256_ipsec_auth_sha512
]
class Test3rdPartyIpsecSymantecIkeAuthSha256IpsecAuthSha512(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42424: Set IKE "auth-algorithm" to SHA256 & "Ipsec auth" to SHA2-512; verify tunnel comes up & end to end traffic works thru tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1] #sha256
        self.ipsec_auth = self.ipsec_auth_data[3] #sha512
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_auth_sha256_ipsec_auth_sha512(self):
        self.systemVxoa3rdPartyIpsecTemp()
