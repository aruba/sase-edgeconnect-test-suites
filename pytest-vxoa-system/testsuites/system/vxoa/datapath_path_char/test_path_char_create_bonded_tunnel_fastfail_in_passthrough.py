import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_fastfail_bonded_tunnel_and_passthrough
]
class TestFastfailBondedTunnelAndPassthrough(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45947: Verify that the fastfail is disabled for passthrough and bonded tunnels
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "overlay_pass"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings thresholds")
        self.configOverlay()
        self.sendIperfTraffic()
        self.step.genStep("Verify fastfail on appliance")
        self.verifyPathchar(self.spsessions[0])

    def test_path_char_create_bonded_tunnel_fastfail_in_passthrough(self):
        self.systemVxoaPathCharTemp()

    def verifyPathchar(self, spsession):
        """
        :param
        :param
        :return:
        """
        tunnelList = []
        tunnelList.append(self.getTunnelByOverlay(spsession, self.tunnel_overlay))
        tunnelList.append(self.getTunnelByOverlay(spsession, "Passthrough_MPLS_%s" % self.overlay_name))
        tunnelList.append(self.getTunnelByOverlay(spsession, "Passthrough_Internet_%s" % self.overlay_name))

        for info in tunnelList:
            self.step.genStep("Verify fastfail for %s" % info)
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show int tunnel %s fastfail" % info)
            self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")