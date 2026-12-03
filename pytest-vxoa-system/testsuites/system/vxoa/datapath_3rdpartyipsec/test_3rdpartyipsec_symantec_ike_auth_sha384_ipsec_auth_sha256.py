import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_auth_sha384_ipsec_auth_sha256
]
class Test3rdPartyIpsecSymantecIkeAuthSha384IpsecAuthSha256(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42372: Set IKE "auth-algorithm" to SHA384 & "Ipsec auth" to SHA2-256; verify tunnel comes up & end to end traffic works thru tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[2] #sha384
        self.ipsec_auth = self.ipsec_auth_data[1] #sha256
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_auth_sha384_ipsec_auth_sha256(self):
        self.systemVxoa3rdPartyIpsecTemp()
