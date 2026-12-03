import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_pfsgroup_14
]
class Test3rdPartyIpsecSymantecIpsecPfsgroup14(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42457: Set "perfect Forward Secrecy Group" to 14; verify tunnel is UP and passing traffic.

    author: yizhang
    """
    def init(self):
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_pfsgroup_14(self):
        self.systemVxoa3rdPartyIpsecTemp()
