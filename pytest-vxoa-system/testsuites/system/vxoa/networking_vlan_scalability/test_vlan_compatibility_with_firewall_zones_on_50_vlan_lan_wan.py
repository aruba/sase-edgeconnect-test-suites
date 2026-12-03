import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_compatibility_with_firewall_zones_on_50_vlan_lan_wan,
    pytest.mark.skip()
]
class TestVlanCompWithFirewallZonesOn50Lan50Wan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49536: Verify the VLAN compatibility with Firewall zones on WAN interfaces
    author: ytan
    Disabling the testcase as Testcase is not consistant & requires reboot after configuration.
    """
    def test_vlan_compatibility_with_firewall_zones_on_50_vlan_lan_wan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. From the appliance deployment page, configure 50 VLAN interfaces on LAN network and 50 on WAN network')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan2", num=50, start=2, sps=self.sps[0])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan2", num=self.max_vlan-50, start=52, sps=self.sps[0])

        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=50, start=131, sps=self.sps[1])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=self.max_vlan-50, start=181, sps=self.sps[1])

        self.spsessions[0].execute(("system router rtr4 ip " + lab_credentials.get('ip_1441') + " label 4"))
        self.spsessions[0].execute("wr m")
        self.spsessions[1].execute(("system router rtr1 ip " + lab_credentials.get('ip_1421') + " label 4"))
        self.spsessions[1].execute("wr m")
        time.sleep(2)

        self.step.genInfo("Configure vlan on wanem")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan-50, start=181, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan-50, start=52, interface_name="eth1")
        self.step.genInfo("Configure vlan on tgb")
        self.configureVLANOnTGWanEM(self.tgs[1]["tgsess"], num=50, start=131, interface_name="eth1", target="tg")
        self.step.genInfo("Configure vlan on tga")
        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=50, start=2, interface_name="eth3", target="tg")

        self.step.genStep("2. Configure BIOs with matching LAN Interface traffic and WAN labels to form Overlays and Underlays. Accordingly.")
        self.test_vlans_lan = [random.randint(131, 150), random.randint(151, 165), random.randint(166, 180)]
        self.test_vlans_wan = [random.randint(50, 65), random.randint(66, self.max_vlan-1)]
        self.step.genInfo("Choose random vlans to test: %s" % str(self.test_vlans_lan))
        self.step.genInfo("Choose random MPLS to create overlay: %s" % str(self.test_vlans_wan))

        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}

        self.createOverlay(overlay_data)

        self.step.genStep("3. From tga initiate traffic to tgb via ECVA-ECVB matching the IP address of the VLAN interfaces the FW_Zones are in 'default' zone")

        for vlan in self.test_vlans_lan:
            self.configRouteOnTGB(vlan)
            self.configRouteOnTGA(vlan)

            self.step.genInfo(("Run: ping " + lab_credentials.get('ip_1387') + " -I eth1.%d -c 10") % vlan)
            self.tgs[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1387') + " -I eth1.%d &") % vlan, timeout=5)
            output = self.tgs[1]["tgsess"].execute(("ping " + lab_credentials.get('ip_1387') + " -I eth1.%d -c 10") % vlan)
            assert_true("10 received" in output)
            self.step.genInfo("Vlan %d is allowed." % vlan)

            self.tgs[1]["tgsess"].execute("killall ping")

        self.step.genStep("4. Edit the deployment page and assign Firewall Zones to the LAN and WAN interfaces. Also modify the 'Default Zone as WAN on the BIOs'")
        zones_data = getGmsRestSession(GmsRestURL.ZONES)
        self.step.genInfo(zones_data)
        zones_nextid_data = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        self.zone_next_id = zones_nextid_data["nextId"]
        zones_new = {
                      self.zone_next_id: {
                        "name": "yotan_fz"
                      }
                    }
        ret = postGmsRestSession(GmsRestURL.ZONES, zones_new)
        self.step.genInfo(ret)

        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configVLANZoneForLAN(self.b_deployment, interface_name="wan0")

        time.sleep(100)

        for vlan in self.test_vlans_lan:
            self.configRouteOnTGB(vlan)
            self.configRouteOnTGA(vlan)
            self.step.genInfo("Sleeping 30 secs...")
            time.sleep(30)
            output = self.tgs[1]["tgsess"].execute(("ping " + lab_credentials.get('ip_1387') + " -I eth1.%d -c 10") % vlan)
            assert_true("100% packet loss" in output)
            self.step.genInfo("Vlan %d is denied." % vlan)

        self.step.genStep("5. From tga initiate traffic to tgb matching the IP address of VLAN interfaces.")
        self.configVLANZoneAllowAll()
        self.step.genInfo("Sleeping 40 secs...")
        time.sleep(40)

        for vlan in self.test_vlans_lan:
            self.configRouteOnTGB(vlan)
            self.configRouteOnTGA(vlan)
            self.step.genInfofo("Sleeping 60 secs..")
            output = self.tgs[1]["tgsess"].execute(("ping " + lab_credentials.get('ip_1387') + " -I eth1.%d -c 10") % vlan)
            assert_true("10 received" in output)
            self.step.genInfo("Vlan %d is allowed." % vlan)

        self.step.genStep("6. Modify the Security policy matrix to explicitly permit the required Zone pair not to deny the traffic. ")

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.step.genInfo("Sleeping 240 sec for Tunnel Creation")
        time.sleep(300)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=4, loops=40, interval=60)

    def configRouteOnTGB(self, vlan):
        output = self.tgs[1]["tgsess"].execute("ip route | grep  'via.*eth1\.'")
        lines = output.splitlines()
        for line in lines:
            self.tgs[1]["tgsess"].execute("ip route del %s" % line)
        #ip route add <redacted-ip>/32 via <redacted-ip> dev eth1.175
        self.tgs[1]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1387') + "/32 via 10.21.%d.10 dev eth1.%d") % (vlan, vlan))

    def configRouteOnTGA(self, vlan):
        output = self.tgs[0]["tgsess"].execute("ip route | grep  'via.*eth3\.'")
        lines = output.splitlines()
        for line in lines:
            self.tgs[0]["tgsess"].execute("ip route del %s" % line)
        # ip route add <redacted-ip>/32 via <redacted-ip> dev eth3.51
        self.tgs[0]["tgsess"].execute(("ip route add 10.21.%d.20/32 via " + lab_credentials.get('ip_1386') + " dev eth3.51") % (vlan))

    def configRouteOnWanEM(self, vlan):
        output = self.wanemsession.execute("ip route | grep  'via.*eth2\.%d'" % vlan)
        lines = output.splitlines()
        for line in lines:
            self.wanemsession.execute("ip route del %s" % line)

        self.wanemsession.execute(("ip route add 10.21.%d.20 via " + lab_credentials.get('ip_1416') + " dev eth2") % vlan)

    def configVlanOnTG(self, num=100, start=131):
        for vlan in range(start, start + num):
            self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
            self.tgs[0]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))

    def configVLANZoneForLAN(self, json_data, interface_name="lan0"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for ip in mIf["applianceIPs"]:
                    ip["zone"] = 1

        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        return ret

    def configVLANZoneAllowAll(self):
        zones_data = getGmsRestSession(GmsRestURL.ZONES)
        zone_id = zones_data.keys()[0]
        map_id = zone_id + "_0"  # user configure zone + default zone
        rev_map_id = "0_" + zone_id
        smap = {
              "data": {
                "map1": {
                  map_id: {
                    "prio": {
                      "10": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "allow"
                        }
                      }
                    }
                  },
                  rev_map_id: {
                    "prio": {
                      "10": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "allow"
                        }
                      }
                    }
                  }
                }
              },
              "options": {
                "merge": False,
                "templateApply": False
              }
            }
        ret = appliancePostBySp(RestURL.SECURITY_MAPS, smap, self.sps[1])
        self.step.genInfo(ret)

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.wanemsession = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.orig_smap = applianceGetBySp(RestURL.SECURITY_MAPS, self.sps[1])
        self.tCli = TunnelsCli()
        zones_new = {
            "1": {
                "name": "yotan_fz"
            }
        }
        ret = postGmsRestSession(GmsRestURL.ZONES, zones_new)
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.step.genInfo(ret)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, sps=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                j = 50
                k = 0
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.21.%d.1" % i
                    label = ""
                    if interface_name.startswith("wan"):
                        label = self.wan_labels["MPLS" + str(j)]
                        j = j + 1
                    else:
                        label = self.lan_labels["Data" + str(k)]
                        k = k + 1
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": label,
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sps)
        return ret

    def addInterfaceLabels(self):
        set_labels = {
            "wan": {
                "1": {
                    "name": "MPLS",
                    "active": True,
                    "topology": 0
                },
                "2": {
                    "name": "Internet",
                    "active": True,
                    "topology": 0
                },
                "3": {
                    "name": "LTE",
                    "active": True,
                    "topology": 0
                }
            },
            "lan": {
                "4": {
                    "name": "Voice",
                    "active": True,
                    "topology": 0
                },
                "5": {
                    "name": "Data",
                    "active": True,
                    "topology": 0
                }
            }
        }
        for i in range(6, 56):
            set_labels["lan"][str(i)] = {"name": "Data" + str(i - 6), "active": True, "topology": 0}
        for i in range(56, 106):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 6), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        zones_new = {}
        postGmsRestSession(GmsRestURL.ZONES, zones_new)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.orig_smap = {
                "data": {
                    "map1": {}
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        appliancePostBySp(RestURL.SECURITY_MAPS, self.orig_smap, self.sps[1])
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.removeAllVlansOnInterface(self.tgs[1]["tgsess"], interface_name="eth1")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
