import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.test_tc03_vrf_ha_ha_noboost_mpls_internet_primarys_mpls_down
]
class TestHAHANoBoostMPLSInternetPrimarysMPLSDown(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-62956: Testcase for configure MPLS & Internet as Primary, Local Internet break out using Internet as primary
    and use HA bonding policy, set MPLS down with red and blue segments
    author: mchavda
    Feature: edge ha with vrf
    """
    def init(self):
        self.bonding_policy = 1
        self.wanemsession0 = createWanemCliSession(0)
        self.interfaces = [self.apply_vrf_interface2]
        self.red_vrfs = ["red"]
        self.blue_vrfs = ["blue"]
        self.zones = ["Default"]

    def test_tc03_vrf_ha_ha_noboost_mpls_internet_primarys_mpls_down(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=self.red_vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=self.red_vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=self.blue_vrfs,
                                           zones=self.zones)
        self.restoreVRRPPriority()
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment=self.blue_vrfs[0], action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.blue_vrfs[0],
                                   dst_segment=self.red_vrfs[0], action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment="Default", action="allow")
        self.addIntersegment_DNAT(src_segment=self.red_vrfs[0], dst_segment=self.blue_vrfs[0],
                                  dst_ip=self.dnat_dest_ip2)
        self.addIntersegment_DNAT(src_segment=self.blue_vrfs[0], dst_segment=self.red_vrfs[0],
                                  dst_ip=self.dnat_dest_ip3)
        self.systemHAVXOAOverlayTemp()

    def before(self):
        self.step.genStep("Set %s down on wanem0 to make MPLS down." % self.wanem_mpls)
        self.wanemsession0.execute("ip link set %s down" % self.wanem_mpls)

    def after(self):
        self.step.genStep("Set %s up on wanem0 to make MPLS up again." % self.wanem_mpls)
        self.wanemsession0.execute("ifup %s" % self.wanem_mpls)
        self.wanemsession0.execute("service network restart")
        self.wanemsession0.execute("service iptables restart")
        self.step.genStep("Verify 3 tunnels are active up on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        time.sleep(10)
        self.step.genInfo("Verify traffic is via MPLS on appliance spa.")
        self.send_Traffic_Ping(self.tgs[0], self.tgs[1])
        time.sleep(40)
        # tunnel_name_spa = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        # tunnel_name_spc = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        tunnel_name_spa = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]
        tunnel_name_spc = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]
        self.verifyTunnelTraffic(100000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[0]))
        self.verifyTunnelTraffic(100000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[1]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[0]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[1]))

    def verifyFlow(self):
        flows = self.fCli.getFlows(self.spsessions[0], ports=['0'])
        tunnel_name = ["to_%s_%s" % (self.sp_names[2], self.ol_name), self.MPLS1_tunnel % self.sp_names[2],
                       self.INET1_tunnel % self.sp_names[2]]
        found = False
        self.step.genInfo("Check if it is on tunnel  %s on spa." % tunnel_name)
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
        tunnel_name = ["to_%s_%s" % (self.sp_names[0], self.ol_name),  self.MPLS1_tunnel % self.sp_names[0],
                       self.INET1_tunnel % self.sp_names[0]]
        self.step.genInfo("Check if it is on tunnel  %s on spb." % tunnel_name)
        for i in range(10):
            flows = self.fCli.getFlows(self.spsessions[2], ports=['0'])
            for flow in flows["Flows"]:
                if flow['tunnel'] in tunnel_name:
                    found = True
                    break
            if not found:
                time.sleep(2)
            else:
                break
        assert_true(found)

        # tunnel_name_spa = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        # tunnel_name_spc = ["to_%s_MPLS-MPLS" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        tunnel_name_spa = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]
        tunnel_name_spc = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]
        self.step.genInfo("Verify traffic is via Internet on appliance spa.")
        self.verifyTunnelTraffic(0,  self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[0]))
        self.verifyTunnelTraffic(100000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[1]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[0]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spc[1]))

    def send_PT_Traffic(self):
        pass

    def verifyPTFlow(self):
        pass

    def createOverlay(self):
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "yotan_acl"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Add and apply Overlay with %s on GMS." % bonding_policy_map[str(self.bonding_policy)])
        self.step.genStep(
            "Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (
                self.ol_name, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": []},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],
                                     "backup": [], "crossConnect": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]]}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.ol_id)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3)
        self.step.genStep("Verify 6 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6)

    def tearDown_Case(self):
        self.wanemsession0.execute("ifup %s" % self.wanem_mpls)
        closeWanemCliSession(self.wanemsession0)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment=self.blue_vrfs[0], action="deny")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.blue_vrfs[0],
                                   dst_segment=self.red_vrfs[0], action="deny")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment="Default", action="deny")
        self.deleteIntersegment_DNAT('red')
        self.deleteIntersegment_DNAT('blue')




