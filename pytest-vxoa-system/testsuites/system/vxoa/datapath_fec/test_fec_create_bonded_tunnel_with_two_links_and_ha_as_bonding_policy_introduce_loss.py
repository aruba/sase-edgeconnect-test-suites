import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_mini,
    pytest.mark.test_fec_create_bonded_tunnel_with_two_links_and_ha_as_bonding_policy_introduce_loss
]
class TestCreateBondedTunnelWithTwoLinksAndHAAsBondingPolicyIntroduceLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45959:CABT with one link as primary and other as backup using HA BP.
    Verify tunnel with "show int tunnel <BT> configured" Introduce the 5% loss in the link and check FEC ratio (cur) is 1:5 and Fec on (cur) is yes.
    Also verify live view
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "two_links"
        self.delay_jitter_loss = "0 0 0.5"
        self.ratio_low = 1
        self.ratio_high = 3
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['yes', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']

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

    def test_fec_create_bonded_tunnel_with_two_links_and_ha_as_bonding_policy_introduce_loss(self):
        self.systemVxoaFECTemp()
        #self.old_overhead = self.k_overhead

        # Increase the loss to 1.5%
        self.delay_jitter_loss = "0 0 1.5"
        self.ratio_low = 1
        self.ratio_high = 3
        rmWanemDelay(self.wanemsessions[0])
        self.configureDelayJitterLossOnWanem()
        self.getBondedTunnelConfiguration()
        self.verifyDelayJitterLossIntroduced()
        self.verifyFEC()
        #assert_true(self.k_overhead > self.old_overhead)
        #self.old_overhead = self.k_overhead

        # Increase the loss to 5%
        self.delay_jitter_loss = "0 0 5"
        self.ratio_low = 1
        self.ratio_high = 3
        rmWanemDelay(self.wanemsessions[0])
        self.configureDelayJitterLossOnWanem()
        self.getBondedTunnelConfiguration()
        self.verifyDelayJitterLossIntroduced()
        self.verifyFEC()
        #assert_true(self.k_overhead > self.old_overhead)
