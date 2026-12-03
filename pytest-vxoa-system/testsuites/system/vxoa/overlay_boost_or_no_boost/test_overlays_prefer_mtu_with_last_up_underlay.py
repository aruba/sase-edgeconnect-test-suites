import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay_boost,
    pytest.mark.overlays_boosts_common,
    pytest.mark.test_overlays_prefer_mtu_with_last_up_underlay
]
class TestOverlaysPreferMtuWithLastUpUnderlay(SystemVxoaBoostPerOverlayTemp, FlowsHelpers, TestCase):
    """
    VXOA-52803: Overlayprefering MTU of down Underlay tunnel-mtu 900
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.tgs = []
        self.wanemsession = createWanemCliSession()

    def before(self):
        self.add_Apply_Overlay()
        self.tunnel_labels_map = [{"to_AR-ECM_MPLS-MPLS": "", "to_AR-ECM_Internet-Internet": ""},
                                  {"to_AR-ECS_MPLS-MPLS": "", "to_AR-ECS_Internet-Internet": ""}]
        self.overlay_name = ["to_AR-ECM_%s" % self.ol, "to_AR-ECS_%s" % self.ol]
        self.flushTunnelName()

    def getConfigurationMTU(self):
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo("Current default mtu is %d" % overlay_manager_settings["settings"]["1"]["mtu"])
        return overlay_manager_settings["settings"]["1"]["mtu"]

    def postConfigurationMTU(self):
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i in range(1,6):
            if str(i) in overlay_manager_settings["settings"]:
                if "mtu" in overlay_manager_settings["settings"][str(i)]:
                    overlay_manager_settings["settings"][str(i)]["mtu"] = 900

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager_settings)

    def flushTunnelName(self):
        for i in range(len(self.tunnel_labels_map)):
            for key_name in self.tunnel_labels_map[i]:
                self.tunnel_labels_map[i][key_name] = self.getTunnelByOverlay(self.spsessions[i], key_name)

    def test_overlays_prefer_mtu_with_last_up_underlay(self):
        self.before()
        self.orig_mtu = self.getTunnelMTU(self.spsessions[0], tunnel_name=self.overlay_name[0]).strip()
        self.default_mtu = str(self.getConfigurationMTU())
        if self.default_mtu != "900":
            self.step.genInfo("Default mtu value is not 900, reset it to 900")
            self.postConfigurationMTU()

        self.default_mtu = str(self.getConfigurationMTU())
        assert_true(self.default_mtu == "900")

        self.step.genInfo("The orig running mtu is %s" % self.orig_mtu)

        self.step.genStep("Run 'ifdown eth1' to make underlay via MPLS down.")
        self.wanemsession.execute("ifdown eth1")

        self.step.genStep("Check one tunnel is down")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        self.step.genStep("Check overlay mtu not changed")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("Remove underlay on both appliances")
        self.deleteUnderlay(self.sps[0], tunnel_name=self.tunnel_labels_map[0]["to_AR-ECM_MPLS-MPLS"])
        self.deleteUnderlay(self.sps[1], tunnel_name=self.tunnel_labels_map[1]["to_AR-ECS_MPLS-MPLS"])

        self.step.genStep("Check one tunnel generated and down")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        for i in range(2):
            tunnel_name = "to_AR-ECM_MPLS-MPLS" if i == 0 else "to_AR-ECS_MPLS-MPLS"
            for j in range(60):
                output = self.spsessions[i].execute("show tunnel %s" % tunnel_name)
                if "Unknown Tunnel" in output:
                    time.sleep(5)
                    self.step.genInfo("New tunnel is not rebuild, wait for time %s" % ((j+1) * 5))
                else:
                    break
        self.flushTunnelName()

        mtu = self.getTunnelMTU(self.spsessions[0], tunnel_name="to_AR-ECM_Internet-Internet").strip()
        #assert_true(mtu == self.default_mtu)
        assert_true(mtu == self.orig_mtu)

        mtu = self.getTunnelMTU(self.spsessions[1], tunnel_name="to_AR-ECS_Internet-Internet").strip()
        #assert_true(mtu == self.default_mtu)
        assert_true(mtu == self.orig_mtu)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("Change all tunnels down and overlay mtu not changed")
        self.wanemsession.execute("ifdown eth3")

        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=0, loops=40, interval=20)

        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("Change internet underlay is up and mtu not changed")
        self.wanemsession.execute("ifup eth3")

        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("Check all underlays up and mtu of overlay is not changed.")
        self.wanemsession.execute("ifup eth1")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=3, loops=40, interval=20)

        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("Repeat the test vice versa, Make MPLS tunnel up and Internet tunnel down")
        self.wanemsession.execute("ifdown eth3")

        self.step.genStep("Check one tunnel generated and down")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        mtu = self.getTunnelMTU(self.spsessions[0], tunnel_name="to_AR-ECM_MPLS-MPLS").strip()
        assert_true(mtu == self.orig_mtu)

        mtu = self.getTunnelMTU(self.spsessions[1], tunnel_name="to_AR-ECS_MPLS-MPLS").strip()
        assert_true(mtu == self.orig_mtu)

        self.step.genStep("Remove underlay on both appliances")
        self.deleteUnderlay(self.sps[0], tunnel_name=self.tunnel_labels_map[0]["to_AR-ECM_Internet-Internet"])
        self.deleteUnderlay(self.sps[1], tunnel_name=self.tunnel_labels_map[1]["to_AR-ECS_Internet-Internet"])

        self.step.genStep("Check one tunnel generated and down")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        for i in range(2):
            tunnel_name = "to_AR-ECM_Internet-Internet" if i == 0 else "to_AR-ECS_Internet-Internet"
            for j in range(60):
                output = self.spsessions[i].execute("show tunnel %s" % tunnel_name)
                if "Unknown Tunnel" in output:
                    time.sleep(5)
                    self.step.genInfo("New tunnel is not rebuild, wait for time %s" % ((j + 1) * 5))
                else:
                    break
        self.flushTunnelName()

        self.wanemsession.execute("ifdown eth1")

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=0, loops=40, interval=20)

        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("MPLS tunnel is up and Internet is down")
        self.wanemsession.execute("ifup eth1")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.wanemsession.execute("ifup eth3")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=3, loops=40, interval=20)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        ##################################################
        self.step.genStep("Repeat the test 3rd times, remove all tunnels and check mtu")
        self.wanemsession.execute("ifdown eth1")
        self.wanemsession.execute("ifdown eth3")

        self.step.genStep("Remove underlay on both appliances")
        self.deleteUnderlay(self.sps[0], tunnel_name=self.tunnel_labels_map[0]["to_AR-ECM_Internet-Internet"])
        self.deleteUnderlay(self.sps[0], tunnel_name=self.tunnel_labels_map[0]["to_AR-ECM_MPLS-MPLS"])
        self.deleteUnderlay(self.sps[1], tunnel_name=self.tunnel_labels_map[1]["to_AR-ECS_Internet-Internet"])
        self.deleteUnderlay(self.sps[1], tunnel_name=self.tunnel_labels_map[1]["to_AR-ECS_MPLS-MPLS"])

        for i in range(2):
            tunnel_name = "to_AR-ECM_Internet-Internet" if i == 0 else "to_AR-ECS_Internet-Internet"
            for j in range(60):
                output = self.spsessions[i].execute("show tunnel %s" % tunnel_name)
                if "Unknown Tunnel" in output:
                    time.sleep(5)
                    self.step.genInfo("New tunnel is not rebuild, wait for time %s" % ((j + 1) * 5))
                else:
                    break
        self.flushTunnelName()

        self.step.genStep("Check one tunnel generated and down")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=0, loops=40, interval=20)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=0, loops=40, interval=20)

        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.step.genStep("MPLS tunnel is up and Internet is down")
        self.wanemsession.execute("ifup eth1")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=2, loops=40, interval=20)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)

        self.wanemsession.execute("ifup eth3")
        for i in range(2):
            self.tCli.verifyTunnelsUpCount(self.spsessions[i], max_tun=3, loops=40, interval=20)

        self.step.genStep("Check mtu of overlay is not changed.")
        for i in range(2):
            mtu = self.getTunnelMTU(self.spsessions[i], tunnel_name=self.overlay_name[i]).strip()
            assert_true(mtu == self.orig_mtu)


    def getTunnelMTU(self, spsession, tunnel_name=""):
        ret = spsession.execute("show tunnel %s" % tunnel_name)
        mtu = re.findall("MTU:(.*)", ret)[0].split(")")[0]
        return mtu

    def deleteUnderlay(self, sps, tunnel_name=""):
        ret = applianceRestDeleteBySp(RestURL.TUNNELS + "/" + tunnel_name, sps)
        self.step.genInfo("Delete tunnel: %s" % ret)


    def tearDown_Case(self):
        self.wanemsession.execute("ifup eth1")
        self.wanemsession.execute("ifup eth3")

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            for spsession in self.spsessions:
                spsession.execute('no access-list %s 10' % self.acl_name)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
