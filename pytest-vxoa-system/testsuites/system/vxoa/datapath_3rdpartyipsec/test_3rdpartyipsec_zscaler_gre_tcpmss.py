import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_gre_tcpmss
]
class Test3rdPartyIpsecZscalerGreTcpmss(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-31986: Set Max TCP MSS = 1000, verify Passthrough GRE tunnel traffic is clamped to mss = 1000, verify with z-scaler.

    author: yizhang
    """
    def init(self):
        self.tcpmss = random.randint(500, 900)
        self.local_ip = [self.tb_params['ecv1-wan0-sub-ip']]
        self.zen = self.drive_data['zen_gre']

    def restore(self):
        self.configMaxTcpMss()

    def createPtTunnel(self):
        tunnel = {
                self.pt_tunnel[0]:
                    {
                        "alias":self.pt_tunnel[0],
                        "mode":"gre_ip",
                        "source":self.local_ip[0],
                        "destination":self.zen[0],
                        "peername":self.service[0],
                        "admin":"up",
                        "max_bw_auto":True,
                        "max_bw":0,
                        "nat_mode":"snat",
                        "ipsec_enable":False,
                        "presharedkey":""
                    }
                }
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[0])

    def test_3rdpartyipsec_zscaler_gre_tcpmss(self):
        self.systemVxoa3rdPartyTcpmssTemp()
