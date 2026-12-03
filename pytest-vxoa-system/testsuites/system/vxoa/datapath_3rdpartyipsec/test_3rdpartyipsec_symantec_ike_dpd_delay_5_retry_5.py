import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_symantec_ike_dpd_delay_5_retry_5
]
class Test3rdPartyIpsecSymantecIkeDpdDelay5Retry5(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42438: Test IKE DPD with default values of 5 secs and 5 tries.

    author: yizhang
    """
    def init(self):
        self.ike_dpd_delay = self.ike_dpd_delay_data[1]  #5
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_dpd_delay_5_retry_5(self):
        self.systemVxoa3rdPartyIpsecTemp()
