import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b2,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_overlay_cross_connect_primary_backup_ha_inbound,
    pytest.mark.skip()
]
class TestShaperAbsoluteMaxBandwidthOverlayCrossConnectPrimaryBackupHaInbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32533: Verify Absolute Max BW with bonded tunnel (Primary - Backup) cross connect enabled.  (HA mode) (Inbound Shaper)

    author: yizhang
    """
    def init(self):
        self.timeout = 120
        self.direction = 'inbound'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.deviation = 0.05
        self.deviation_for_all = 0.15

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.underlay_tunnels[0]['id'], "filter": "0"}, self.sps[0])
        bw2 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.underlay_tunnels[1]['id'], "filter": "0"}, self.sps[0])
        bw3 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1, bw2, bw3]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])  # 3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3])  # 2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, bw1 + bw2 + bw3 + bw4 + bw5, 0, bw1 + bw2 + bw3 + bw4 + bw5]

    def test_shaper_absolute_max_bandwidth_overlay_cross_connect_primary_backup_ha_inbound(self):
        self.configureDeployment()
        self.restoreOverlay()
        self.applyOverlayWithCrossConnect('ha', {'primary':['2'], 'backup': ['6']})

        peer_name = self.sps[1]['name']
        self.underlay_tunnels = [applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s_INET1' % peer_name, self.sps[0])[0]]
        self.underlay_tunnels.append(applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s_INET2' % peer_name, self.sps[0])[0])
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])

        self.systemVxoaShaperTemp()

    def restore(self):
        self.restoreOverlay()
        self.restoreDeployment()
