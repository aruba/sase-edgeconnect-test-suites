import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_noencap_tcpmss
]
class Test3rdPartyIpsecZscalerNoencapTcpmss(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-31987: Set Max TCP MSS = 1000, verify Passthrough no-encap tunnel traffic is clamped to mss = 1000, verify with z-scaler.

    author: yizhang
    """
    def init(self):
        self.tcpmss = random.randint(500, 900)

    def restore(self):
        self.configMaxTcpMss()

    def createPtTunnel(self):
        tunnel = {
                self.pt_tunnel[0]:
                    {
                        "alias":self.pt_tunnel[0],
                        "mode":"no_encap",
                        "source":self.local_ip[0],
                        "destination":self.remote_ip[0],
                        "peername":self.service[0],
                        "admin":"up",
                        "max_bw_auto":True,
                        "max_bw":0,
                        "nat_mode":"snat",
                        "ipsec_enable":False
                    }
                }
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[0])

    def test_3rdpartyipsec_zscaler_noencap_tcpmss(self):
        self.systemVxoa3rdPartyTcpmssTemp()
