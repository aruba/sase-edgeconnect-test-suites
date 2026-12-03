import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_change_traffic_man
]
class TestBondedTunnelTrafficManagement(SystemVxoaPathCharTemp, TestCase):
    """
    Change the traffic class, LAN DSCP and WAN DSCP for BIO, with loss, latency and jitter,
    verify the pathchar stats for underlay and overlay tunnels.
    Author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "BIO_traffic"
        self.delay_jitter_loss = "100 30 10"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": [],
                             "multiCrossConnect": self.multiCrossConnect
                             },
                "trafficClass": "2",
                "boostTraffic": False,
                "lanDscp": "9",
                "wanDscp": "ef"
                }
        self.configOverlay(data)
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()


    def test_path_char_create_bonded_tunnel_change_traffic_man(self):
        self.systemVxoaPathCharTemp()