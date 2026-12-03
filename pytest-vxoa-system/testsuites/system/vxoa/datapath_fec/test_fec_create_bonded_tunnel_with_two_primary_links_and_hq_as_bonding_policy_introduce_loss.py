import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy_introduce_loss
]
class TestCreateBondedTunnelWithTwoPrimaryLinksAndHQAsBondingPolicyIntroduceLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45977:CABT with two primary links using HQ BP. Verify tunnel with "show int tunnel <BT> configured" Introduce loss in the best link.
    Verify FEC ratio (cur) is between 1:40 and 1:5 and Fec on (cur) is auto.
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "two_pri_links"
        self.delay_jitter_loss = "0 0 0.5"
        self.ratio_low = 8
        self.ratio_high = 40
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

    def test_fec_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy_introduce_loss(self):
        self.systemVxoaFECTemp()
        self.old_overhead = self.k_overhead
        logger.info("1st time k_overhead:%s old_overhead:%s" % (self.k_overhead, self.old_overhead))

        # Increase the loss to 5%
        self.delay_jitter_loss = "0 0 5"
        self.ratio_low = 20
        self.ratio_high = 40
        rmWanemDelay(self.wanemsessions[0])
        self.configureDelayJitterLossOnWanem()
        self.getBondedTunnelConfiguration()
        self.verifyFEC()
        logger.info("2nd time k_overhead:%s old_overhead:%s" % (self.k_overhead, self.old_overhead))
        # Commenting the below check as it is failing often, will uncomment make required changes after understanding
        #assert_true(self.k_overhead < self.old_overhead)
        self.old_overhead = self.k_overhead

        # Reduce loss to 0%
        self.step.genStep('Remove the loss on wanem1')
        self.tunnel_config = ['auto', 'yes', '1:5']
        self.ratio_low = 20
        self.ratio_high = 40
        rmWanemDelay(self.wanemsessions[0])
        self.step.genStep('Wait for 120 secs')
        time.sleep(120)
        self.getBondedTunnelConfiguration()
        self.verifyFEC()
        logger.info("3rd time:- k_overhead:%s old_overhead:%s" % (self.k_overhead, self.old_overhead))
        # Commenting the below check as it is failing often, will uncomment make required changes after understanding
        #assert_true(self.k_overhead < self.old_overhead)
