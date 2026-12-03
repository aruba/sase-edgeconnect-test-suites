import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_match_lan_port_introduce_loss
]
class TestBondedTunnelMatchLanPort(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45931: Create a bonded tunnel with two primary links and match LAN port, introduce loss in one link, verify pathchar stats
    author: zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "lanport_loss"
        self.delay_jitter_loss = "0 0 10"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, 'match': {'interfaceLabel': '5'},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": [],
                             "multiCrossConnect": self.multiCrossConnect
                             }
                }
        self.configOverlay(data)
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_match_lan_port_introduce_loss(self):
        self.systemVxoaPathCharTemp()
