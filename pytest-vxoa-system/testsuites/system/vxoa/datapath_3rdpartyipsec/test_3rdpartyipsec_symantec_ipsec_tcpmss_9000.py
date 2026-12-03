import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_tcpmss_9000
]
class Test3rdPartyIpsecSymantecIpsecTcpmss9000(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42464: Set Max TCP MSS on system page to 9000; verify tunnel comes up and appliance limits TCP MSS to 9000.

    author: yizhang
    """
    def init(self):
        self.tcpmss = '9000'
        self.ipsec_pfs_enable = True
        self.remote_ip = self.drive_data['symantec_remote_ip']

    def restore(self):
        self.configMaxTcpMss()

    def test_3rdpartyipsec_symantec_ipsec_tcpmss_9000(self):
        self.systemVxoa3rdPartyTcpmssTemp()