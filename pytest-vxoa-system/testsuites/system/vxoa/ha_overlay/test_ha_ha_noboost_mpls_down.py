import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common,
    pytest.mark.TestHAHANoBoostMPLSDown
]
class TestHAHANoBoostMPLSDown(SystemHAVXOAOverlayTemp, TestCase):
    """
    VXOA-30996: Configure HA between two appliances and set MPLS down & then verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 1
        self.wanemsession0 = createWanemCliSession(0)

    def test_HAHANoBoostMPLSDown(self):
        self.systemHAVXOAOverlayTemp()

    def before(self):
        self.step.genStep("Set eth1 down on wanem1 to make MPLS down.")
        self.wanemsession0.execute("ip link set eth1 down")

    def verifyFlow(self):
        found = False
        tunnel_name = "to_%s_%s" % (self.sp_names[2], self.ol_name)
        for i in range(10):
            flows = self.fCli.getFlows(self.spsessions[0], ports=['0'])
            for flow in flows["Flows"]:
                if flow['tunnel'] in tunnel_name:
                    found = True
                    break
            if not found:
                time.sleep(2)
            else:
                break
        assert_true(found)

        found = False
        tunnel_name = "to_%s_%s" % (self.sp_names[2], self.ol_name)
        for i in range(10):
            flows = self.fCli.getFlows(self.spsessions[1], ports=['0'])
            for flow in flows["Flows"]:
                if flow['tunnel'] in tunnel_name:
                    found = True
                    break
            if not found:
                time.sleep(2)
            else:
                break
        assert_false(found)

        tunnel_name_spa = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        tunnel_name_spc = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        self.step.genInfo("Verify traffic is via Internet on appliance spa.")
        self.verifyTunnelTraffic(0, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[0]))
        self.verifyTunnelTraffic(1000000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[1]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[0]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[1]))

    def after(self):
        self.step.genStep("Set eth1 up on wanem1 to make MPLS up again.")
        self.wanemsession0.execute("ifup eth1")
        self.step.genStep("Verify 3 tunnels are active up on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        time.sleep(10)
        self.step.genInfo("Verify traffic is via MPLS on appliance spa.")
        self.send_Traffic_Ping(self.tgs[0], self.tgs[1])
        time.sleep(10)
        tunnel_name_spa = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        tunnel_name_spc = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]

        self.step.genInfo("Verify traffic is via Internet on appliance spa.")
        self.verifyTunnelTraffic(1000000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[0]))
        self.verifyTunnelTraffic(0, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[1]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[0]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[1]))

    def tearDown_Case(self):
        self.wanemsession0.execute("ifup eth1")
        closeWanemCliSession(self.wanemsession0)



