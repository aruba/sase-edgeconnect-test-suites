import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_create_bonded_tunnel_boost_enabled_introduce_loss
]
class TestBondedTunnelBoostEnable(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45932: Create a bonded tunnel with two primary links and boost enabled, introduce loss in one link, verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "lanport_loss"
        self.delay_jitter_loss = "0 0 10"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        registration = {
            "license": {
                "boost": {
                    "enable": True,
                    "bandwidth": 5000
                }
            }
        }
        self.configLicense(registration)

        data = {"name": self.overlay_name, 'match': {'interfaceLabel': '5'},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": [],
                             "multiCrossConnect": self.multiCrossConnect
                             },
                'boostTraffic': True
                }
        self.configOverlay(data)
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_boost_enabled_introduce_loss(self):
        self.systemVxoaPathCharTemp()

    def abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.configLicense()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            rmWanemDelay(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[0])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
            self.abortSendTrafficsByIperf()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
