import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_dpd_delay_0_retry_0
]
class Test3rdPartyIpsecSymantecIkeDpdDelay0Retry0(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42439: Test IKE DPD set to "0"; verify tunnel is up.

    author: yizhang
    """
    def init(self):
        self.ike_dpd_delay = self.ike_dpd_delay_data[2]  #0
        self.ike_dpd_retry = self.ike_dpd_retry_data[1]  #0
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_dpd_delay_0_retry_0(self):
        self.systemVxoa3rdPartyIpsecTemp()
