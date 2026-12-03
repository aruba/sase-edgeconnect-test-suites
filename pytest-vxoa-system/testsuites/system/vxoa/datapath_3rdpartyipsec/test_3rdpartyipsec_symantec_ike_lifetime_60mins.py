import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_lifetime_60mins
]
class Test3rdPartyIpsecSymantecIkeLifetime60mins(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42437: Set IKE lifetime to 60 mins; verify tunnel comes up.

    author: yizhang
    """
    def init(self):
        self.ike_lifetime = self.ike_lifetime_data[1]  #60
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_lifetime_60mins(self):
        self.systemVxoa3rdPartyIpsecTemp()
