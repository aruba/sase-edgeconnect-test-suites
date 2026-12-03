import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay,
    pytest.mark.overlays_sd_wan,
    pytest.mark.TestOverlaysSDWANTest9
]
class TestOverlaysSDWANTest9(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture, FlowsHelpers, TestCase):
    """
    vxoa-4177:SDWAN HA Bonding Policy Torture Test 9
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"])  # This name is from Components section
        self.wanemsessions = [createWanemCliSession(0), createWanemCliSession(1)]

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["50000 50000 0 90", ""],
                     ["", "50000 50000 0 90"]
                     ]

        self.expect_lost_ratio = 100
        self.skip_errors = True

    def after(self):
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are down.")

        i = 0
        hostname = re.findall(r'Hostname: (\S*)', self.spsessions[1].execute("show hosts"))[0]
        while i < 100:
            result = self.spsessions[0].execute("show tunnel %s summary" % self.__getTunnelByOverlay(self.spsessions[0], "to_%s_%s" % (hostname, self.ol)))
            result_array = result.splitlines()
            for line in result_array:
                if "bondedTunnel_" in line and "Down" in line:
                    return
            i = i + 1
            time.sleep(3)
        assert_true(0, "Overlay is not down. Please check")

    def __getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name


    def test_OverlaysSDWANTest9(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture()


