import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_lifetime_1800_lifesize_50
]
class Test3rdPartyIpsecSymantecIpsecLifetime1800Lifesize50(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42453: Change IPSet lifetime to 1800 mins with 50 bytes; verify tunnel comes up and traffic traverses over the tunnel.

    author: yizhang
    """
    def init(self):
        self.ipsec_lifetime = self.ipsec_lifetime_data[3]  #1800
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1]  #50
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_lifetime_1800_lifesize_50(self):
        self.systemVxoa3rdPartyIpsecTemp()
