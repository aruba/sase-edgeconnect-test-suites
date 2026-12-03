import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_zscaler_ipsec_tcpmss
]
class Test3rdPartyIpsecZscalerIpsecTcpmss(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45245: Set Max TCP MSS = 1000, verify Passthrough IPSec tunnel traffic is clamped to mss = 1000, verify with z-scaler.

    author: yizhang
    """
    def init(self):
        self.tcpmss = random.randint(500, 900)
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def restore(self):
        self.configMaxTcpMss()

    def test_3rdpartyipsec_zscaler_ipsec_tcpmss(self):
        self.systemVxoa3rdPartyTcpmssTemp()