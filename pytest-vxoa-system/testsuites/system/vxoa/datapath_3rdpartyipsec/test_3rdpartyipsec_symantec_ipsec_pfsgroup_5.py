import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_pfsgroup_5
]
class Test3rdPartyIpsecSymantecIpsecPfsgroup5(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42456: Set "perfect Forward Secrecy Group" to 5; verify tunnel is UP and passing traffic.

    author: yizhang
    """
    def init(self):
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[3]  # 5

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_pfsgroup_5(self):
        self.systemVxoa3rdPartyIpsecTemp()
