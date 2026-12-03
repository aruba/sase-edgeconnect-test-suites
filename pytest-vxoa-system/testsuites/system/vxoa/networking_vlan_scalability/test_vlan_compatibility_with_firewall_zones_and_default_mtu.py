import lab_credentials
import pytest
import time

from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import json
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_compatibility_with_firewall_zones_and_default_mtu
]
class TestVlanCompatibilityWithFirewallZonesAndDefaultMtu(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    TE-1152: VXOA-69593: flows getting deny due to wrong zone after changing Lan0 MTU
    author: sselvarajan
    Steps:
        1)Configure vlan interfaces in lan2.(vlan 45, 46 ,47 )
        2)Configure BIO with breakout local on wan2 interface and apply on appliance ecva.Verify the passthrough tunnels
        3)Create non-default zones and apply on the sub-interfaces(lan2.45, lan2.46)
        4)Allow the traffic bw non-default and default zone.
        5)Send internet traffic from TGA(ping <redacted-ip>) and verify the flow details- zone info.
        6)Modify the MTU value of lan2.45 to 1300.
        7)Verify the MTU value of lan2.45 in cli "show interface lan2.45"
        8)Send internet traffic from TGA(ping <redacted-ip>) and verify the flow details- zone info.
          Traffic should not be denied.
    """
    def init(self):
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.addInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.zones = ['test_zones1', 'test_zones2']
        self.tg_name = ["autovls-tga"]
        self.wan_labels = [self.drive_data['wan_labels'][1]]
        self.tgs = []
        if len(self.tg_name) > 0:
            self.tgs = createSpecificTgInfos(self.tg_name, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk_id = [appliance['nePk'] for appliance in appliances if appliance['hostName'].endswith('a')]
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        # self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        # self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.wanemsession = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.wanemsession.execute("iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE")
        self.Add_Apply_Overlay()
        self.orig_smap = applianceGetBySp(RestURL.SECURITY_MAPS, self.sps[0])
        self.new_zone_id = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        zones_new = {
            str(self.new_zone_id['nextId']): {
                "name": self.zones[0]
            },
            str(self.new_zone_id['nextId']+1): {
                "name": self.zones[1]
            }
        }
        self.step.genInfo(zones_new)
        ret = postGmsRestSession(GmsRestURL.ZONES, zones_new)
        self.step.genStep("Delete security policies map")
        self.deleteSecurityPolicyMap(self.sps[0])
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))

    def addInterfaceLabels(self):
        self.step.genStep("Configure labels in GMS")
        set_labels = {
            "wan": {"1": {"name": "MPLS", "active": True, "topology": 0},
                    "2": {"name": "Internet", "active": True, "topology": 0},
                    "3": {"name": "LTE", "active": True, "topology": 0}},
            "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                    "5": {"name": "Data", "active": True, "topology": 0}}
        }
        self.step.genInfo(set_labels)
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()
        time.sleep(30)

    def ModifyMtuAppliance(self, spsession, mtu_size='1500'):
        spsession.execute("no cli session paging enable")
        cmds = ["interface lan2.45 mtu {}".format(mtu_size), "wr m"]
        for cmd in cmds:
            spsession.execute(cmd, timeout=120)

    def verifyMtuAppliance(self, spsession, mtu_size='1500'):
        # val = "1300"
        data = spsession.execute("show interfaces lan2.45")
        self.step.genInfo("MTU of lan2.45 interface: \n {}".format(data))
        pattern = r"MTU\:\s+(\d{1,4})"
        assert_true(mtu_size == re.search(pattern, data).group(1), "MTU value 1300 is not updated for lan2.45 interface")

    def verifyFlows(self, loops=20, ips=[], tunnel=""):
        for i in range(loops):
            self.step.genInfo("Try %d times to check flow: %s" % (i, tunnel))
            self.flows = self.fCli.getFlows(self.spsessions[0])
            for flow in self.flows['Flows']:
                if flow["ip1"] in ips and flow["ip2"] in ips and tunnel in flow["tunnel"]:
                    self.step.genInfo("Found the right flow and return.")
                    return True
            time.sleep(5)

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        if port == '0' or port == '54665' or port == '53' or port == '22':
            flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        else:
            flows = applianceGetBySp(RestURL.FLOWS_S2 % (port), sp)['flows']
        self.step.genInfo(flows)

        flow = \
            [x for x in flows if
             port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        self.step.genInfo(raw_info)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % flows)
        return details

    def test_vlan_compatibility_with_firewall_zones_and_default_mtu(self):
        self.systemVxoaVLANScalabilityTemp()

    def Add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with breakout local and apply it to appliances." %(self.ol))
        wan_labels = self.gmsrest.getWANLabels()
        self.step.genInfo("Get wan labels:")
        self.step.genInfo(wan_labels)
        self.step.genInfo("List self.wan_labels:")
        self.step.genInfo(self.wan_labels)
        self.step.genStep("Add acl on both appliances.")
        self.acl_name = genRandomChar("alphabet", 8)
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False
                },
                "internetPolicy": {
                    "policyList": [
                        "local_breakout",
                        "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                        "primary": [
                            wan_labels[self.wan_labels[0]]
                        ],
                        "backup": []
                    }
                },
                "hubInternetPolicies": {},
                'boostTraffic': False,
                "overlayFallbackOption": 3,
                "wanPorts": {"primary": [],
                             "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(nepk=self.nepk_id[0], overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], passthroughinclude=True, max_tun=6, loops=40, interval=20)
        time.sleep(60)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan2", num=3, start=45, sps=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                j = 50
                k = 0
                for i in range(start, start + num):
                    vlan_ip = "10.221.%d.10" % i
                    vlan_id = str(i)
                    # vlan_next = "10.221.%d.1" % i
                    # label = ""
                    label = self.lan_labels["Data"]
                    k = k + 1
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "",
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

    def configureVLANOnTG(self, session, num=3, start=45, interface_name="eth3"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.221.%d.%d netmask 255.255.255.0") % (interface_name, i, i, 20))

    def configure_nat_in_appliance(self, json_data, interface_name="wan2"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf['applianceIPs'][0]["harden"] = 3
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        return ret


    def configVLANZoneForLAN(self, json_data, interface_name="lan0", vlan=None, zone=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for ip in mIf["applianceIPs"]:
                    if 'vlan' in ip.keys():
                        if ip['vlan'] == vlan:
                            ip["zone"] = zone
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        return ret

    def get_seg_zone_id(self, zone_name="Default", seg_name="Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for zones in seg_zone_maps:
            if zones['zoneName'] == zone_name and zones['vrfName'] == seg_name:
                zoneId = zones['zoneId']
                break
        return zoneId

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('Configure VLAN interfaces on LAN network and 50 on WAN network')
        self.configureSubInterfaceFromAppliance(self.a_deployment, sps=self.sps[0])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configVLANZoneForLAN(self.a_deployment, interface_name="lan2", vlan=45, zone=self.new_zone_id['nextId'])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configVLANZoneForLAN(self.a_deployment, interface_name="lan2", vlan=46, zone=self.new_zone_id['nextId']+1)
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configure_nat_in_appliance(self.a_deployment)
        self.configureVLANOnTG(self.tgs[0]['tgsess'])
        time.sleep(60)
        self.tgs[0]['tgsess'].execute(("ip route add " + lab_credentials.get('ip_0385') + "/32 via " + lab_credentials.get('ip_2365')))
        self.step.genStep("Configure security maps to allow bw {} and Default zones.".format(self.zones[0]))

        smap1 = "0_{}".format(self.new_zone_id['nextId'])
        smap2 = "{}_0".format(self.new_zone_id['nextId'])
        securityMaps_data = {"data": {"map1": {smap1: {"prio": {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0}, "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                                                "65535": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0}, "comment": "", "gms_marked": False, "set": {"action": "deny"}}}},
                                               smap2: {"prio": {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0}, "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                                                "65535": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0}, "comment": "", "gms_marked": False, "set": {"action": "deny"}}}}}},
                             "options": {"merge": False, "templateApply": False}}
        self.step.genInfo(securityMaps_data)
        appliancePostBySp("securityMaps", securityMaps_data, self.sps[0])
        self.SendTrafficAndVerifyFlow()
        self.step.genStep("Change the MTU for lan2.45 interface")
        self.ModifyMtuAppliance(self.spsessions[0], mtu_size='1300')
        time.sleep(30)
        self.verifyMtuAppliance(self.spsessions[0], mtu_size='1300')
        self.SendTrafficAndVerifyFlow()

    def SendTrafficAndVerifyFlow(self):
        self.tgs[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0385') + " &"))
        time.sleep(10)
        flow_data = self.getFlowDetailRest((lab_credentials.get('ip_2366')), (lab_credentials.get('ip_0385')), '0', self.sps[0])
        self.step.genInfo("Flow details: \n {}".format(flow_data))
        self.step.genStep("Verifying security zones and action in flow details")
        assert_true(flow_data['General']['Security']['Action'] == 'Allow')
        if self.beyond9500:
            assert_true(str(self.new_zone_id['nextId']) in flow_data['General']['Security']['Flow Source Zone'])
            assert_true("0" in flow_data['General']['Security']['Flow Dest Zone'])
        else:
            assert_true(str(self.new_zone_id['nextId']) in flow_data['General']['Security']['Source Zone'])
            assert_true("0" in flow_data['General']['Security']['Dest Zone'])
        self.tgs[0]['tgsess'].execute('killall ping')

    def tearDown_Case(self):
        self.step.genStep("Testcase teardown")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.wanemsession.execute("iptables -F")
        self.tgs[0]['tgsess'].execute(("ip route del " + lab_credentials.get('ip_0385') + "/32"))
        self.ModifyMtuAppliance(self.spsessions[0])
        time.sleep(30)
        self.verifyMtuAppliance(self.spsessions[0])
        self.removeAllVlansOnInterface(self.tgs[0]['tgsess'], interface_name="eth3")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.step.genStep("Delete security policies map")
        self.deleteSecurityPolicyMap(self.sps[0])
        self.step.genStep("Delete zones")
        postGmsRestSession(GmsRestURL.ZONES, {})
