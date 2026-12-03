import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_lifetime_360_lifesize_0
]
class Test3rdPartyIpsecSymantecIpsecLifetime360Lifesize0(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42451: Test IPSec lifetime timer with default values (Mins|Bytes).

    author: yizhang
    """
    def init(self):
        self.ipsec_lifetime = self.ipsec_lifetime_data[2]  #360
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  #0
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_lifetime_360_lifesize_0(self):
        self.systemVxoa3rdPartyIpsecTemp()
