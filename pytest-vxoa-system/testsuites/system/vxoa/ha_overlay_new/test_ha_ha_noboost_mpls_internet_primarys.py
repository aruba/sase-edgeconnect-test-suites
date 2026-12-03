import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.TestHAHANoBoostMPLSInternetPrimarysNew
]
class TestHAHANoBoostMPLSInternetPrimarys(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-31113: Configure MPLS & Internet as Primary links, Local Internet break out using Internet as primary and use HA bonding policy. then verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 1

    def test_HAHANoBoostMPLSInternetPrimarys(self):
        self.systemHAVXOAOverlayTemp()

    def verifyFlow(self):
        flows = self.fCli.getFlows(self.spsessions[0], ports=['0'])
        tunnel_name = ["to_%s_%s" % (self.sp_names[2], self.ol_name)]
        self.step.genInfo("Check if it is on tunnel  %s on spa." % tunnel_name)
        found = False
        for i in range(10):
            flows = self.fCli.getFlows(self.spsessions[0], ports=['0'])
            for flow in flows["Flows"]:
                if self.beyond9000:
                    if flow['tunnel'] in tunnel_name:
                        found = True
                        break
                else:
                    if flow['tunnel'] in [i[0:22] for i in tunnel_name]:
                        found = True
                        break
            if not found:
                time.sleep(2)
            else:
                break
        assert_true(found)

        found = False
        tunnel_name = ["to_%s_%s" % (self.sp_names[0], self.ol_name)]
        self.step.genInfo("Check if it is on tunnel  %s on spb." % tunnel_name)
        for i in range(10):
            flows = self.fCli.getFlows(self.spsessions[2], ports=['0'])
            for flow in flows["Flows"]:
                if self.beyond9000:
                    if flow['tunnel'] in tunnel_name:
                        found = True
                        break
                else:
                    if flow['tunnel'] in [i[0:22] for i in tunnel_name]:
                        found = True
                        break
            if not found:
                time.sleep(2)
            else:
                break
        assert_true(found)

        #tunnel_name_spa = [ "to_%s_MPLS1-MPLS1" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        #tunnel_name_spb = ["to_%s_MPLS1-MPLS1" % self.sp_names[2], "to_%s_Internet-Internet" % self.sp_names[2]]
        tunnel_name_spa = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]
        tunnel_name_spb = [self.MPLS1_tunnel % self.sp_names[2], self.INET1_tunnel % self.sp_names[2]]

        self.step.genInfo("Verify traffic is via Internet on appliance spa.")
        self.verifyTunnelTraffic(1000000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[0]))
        self.verifyTunnelTraffic(1000000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name_spa[1]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spb[0]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name_spb[1]))

    def verifyPTFlow(self):
        tunnel_name = self.Passthrough_INET1 % self.ol_name
        found = False
        for loop_times in range(10):
            flows = self.fCli.getFlows(self.spsessions[0], ports=['0'])
            for flow in flows["Flows"]:
                if self.beyond9000:
                    if flow['tunnel'] in tunnel_name:
                        found = True
                        break
                else:
                    if flow['tunnel'] in tunnel_name[0:22]:
                        found = True
                        break
            if not found:
                self.spsessions[0].execute("active-flows reset-all")
                time.sleep(20)
                self.send_PT_Traffic()
            else:
                break
        assert_true(found)

        loop_times = 0
        self.step.genStep("Check if via passthrough tunnel and NATed")
        found = False
        for loop_times in range(6):
            details_list = self.getFlowDetailRest(val="0")
            for details in details_list:
                if len(details) > 0:
                    if self.beyond8200:
                        if "NAT" in details and "WAN SNAT" in details['NAT'] and 'NAT type' in details['NAT']['WAN SNAT']:
                            if details['NAT']['WAN SNAT']['NAT type'] == "source-nat" and details['NAT']['WAN SNAT']['NAT IP'] == self.nated_ip:
                                found = True
                                break
                        else:
                            time.sleep(2)
                    else:
                        if "NAT" in details and "NAT" in details['NAT'] and 'NAT type' in details['NAT']['NAT']:
                            if details['NAT']['NAT']['NAT type']=="source-nat" and details['NAT']['NAT']['NAT flow state']=="Forward NAT" and details['NAT']['NAT']['NAT IP'] == self.nated_ip:
                                found = True
                                break
                        elif "NAT Info" in details and "NAT" in details['NAT Info'] and 'NAT type' in details['NAT Info']['NAT']:
                            if details['NAT Info']['NAT']['NAT type'] == "source-nat" and details['NAT Info']['NAT']['NAT flow state']=="Forward NAT" and details['NAT Info']['NAT']['NAT IP'] == self.nated_ip:
                                found = True
                                break
                        elif "NAT Info (Passthrough)" in details and "NAT (Passthrough)" in details['NAT Info (Passthrough)'] and 'NAT type' in details['NAT Info (Passthrough)']['NAT (Passthrough)']:
                            if details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type']=="source-nat" and details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state']=="Forward NAT" and details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT IP'] == self.nated_ip:
                                found = True
                                break
                        else:
                            time.sleep(2)
                else:
                    time.sleep(2)
            if found:
                return
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)
            self.send_PT_Traffic()
        assert_true(loop_times < 5 and found == True)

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
                                           "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]],
                                                             "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.ol_id)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3)
        self.step.genStep("Verify 6 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6)




