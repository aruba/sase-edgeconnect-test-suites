import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_two_links_and_ha_as_bonding_policy_no_loss
]
class TestCreateBondedTunnelWithTwoLinksAndHAAsBondingPolicyNoLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45958:CABT with one link as primary and other as backup using HA BP. Send traffic through tunnels.
    Verify the Fec curr values using CLI command "show int tunnel <BT> configured"; Verify live view
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "two_links"
        self.ratio_low = 1
        self.ratio_high = 6
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            # self.tunnel_config = ['no', 'no', '1:5']
            self.tunnel_config = ['yes', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'no', '1:5']

    def configureDelayJitterLossOnWanem(self):
        pass

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

    def test_fec_create_bonded_tunnel_with_two_links_and_ha_as_bonding_policy_no_loss(self):
        self.systemVxoaFECTemp()