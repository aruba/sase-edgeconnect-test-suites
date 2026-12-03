import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp
from urllib.error import HTTPError
import copy
import re
import time

class SystemVxoaIPv6HaSegmentationTemp(SystemVxoaVRFTemp):
    """
    This is a generic VRF template to configure common vrf methods used by all testcases
    1. Enable vrf
    2. Add segments
    3. Disable Vrf.
    4. Delete segments
    5. Get segments
    8. Enable end to end ZBF (required for vrf builds)
    9. Update deployment profile with vrf
    11. Add loopback with vrf

    author: mchavda
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.sp4 = self.sps[3]
        self.tb_name = ApMgmGlobals.getTestbed().name
        self.traffic_src1 =  self.tb_name + "-TGA1"
        self.traffic_src2 = self.tb_name + "-TGA2"
        self.traffic_src3 = self.tb_name + "-TGA3"
        self.traffic_src4 = self.tb_name + "-TGB1"
        self.traffic_dst1 = self.tb_name + "-TGC1"
        self.traffic_dst2 = self.tb_name + "-TGC2"
        self.traffic_dst3 = self.tb_name + "-TGC3"
        self.traffic_dst4 = self.tb_name + "-TGD1"
        self.flow_src_v6ip1 = self.tb_params['TGA1-ETH1-V6']
        self.flow_src_v6ip2 = self.tb_params['TGA2-ETH1-V6']
        self.flow_src_v6ip3 = self.tb_params['TGA3-ETH1-V6']
        self.flow_src_v6ip4 = self.tb_params['TGB1-ETH1-V6']
        self.flow_dst_v6ip1 = self.tb_params['TGC1-ETH1-V6']
        self.flow_dst_v6ip2 = self.tb_params['TGC2-ETH1-V6']
        self.flow_dst_v6ip3 = self.tb_params['TGC3-ETH1-V6']
        self.flow_dst_v6ip4 = self.tb_params['TGD1-ETH1-V6']
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.google_v6ip = self.drive_data["google_v6ip"][0]
        # self.BIO1 = self.drive_data["BIO"][0]
        # self.ports = self.drive_data['ports']
        # self.dnat_rule_id = self.drive_data['dnat_rule_id']
        # self.snat_ip = self.drive_data['snat_ip']
        # self.route = self.drive_data["route"]
        # self.route_prefix = self.route[0]
        # self.route_nexthop = self.route[1]
        # self.route_interface = self.route[2]
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        # self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        self.tgs_name = [self.traffic_src1, self.traffic_src3]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        # self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        # self.src_ip1 = self.tgs[0]['datapath_ip']
        # self.src_sess2 = self.tgs[1]['tgsess']
        # self.all_src_sess.append(self.src_sess2)
        # self.src_ip2 = self.tgs[1]['datapath_ip']
        self.src_sess3 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess3)
        # self.dst_sess1 = self.tgs[2]['tgsess']
        # self.all_dst_sess.append(self.dst_sess1)
        # self.dst_ip1 = self.tgs[2]['datapath_ip']
        # self.dst_sess2 = self.tgs[3]['tgsess']
        # self.all_dst_sess.append(self.dst_sess2)
        # self.dst_ip2 = self.tgs[3]['datapath_ip']
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp1['name']][0]
        self.nepk2 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp2['name']][0]
        self.nepk3 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp3['name']][0]
        self.nepk4 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp4['name']][0]
        self.nepks = [self.nepk1, self.nepk2, self.nepk3, self.nepk4]

        self.default_seg = "Default"
        self.blue_seg = self.all_segments[0]
        self.red_seg = self.all_segments[1]

        self.default_zone = "Default"
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]

        self.traffic_src_sess = []
        self.traffic_dst_sess = []
        self.Catchall = self.drive_data["BIO"][0]
        self.BIO_name = self.drive_data['BIO'][0]
        self.ha_link = 'lan1'
        self.HA_appliances = self.drive_data['HA_appliances']
        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]
        self.vrrp_data = [
            {
                "pkt_trace": False,
                "adv_timer": 100,
                "preempt": True,
                "tracker": False,
                "holddown": 60,
                "groupId": "10",
                "auth": "",
                "desc": "",
                "enable": "Up",
                "priority": 128,
                "version": "3",
                "vipaddr": str(self.tb_params['ECVA-LAN0-V6'][:-1]) + "4",
                "interface": "lan0",
                "mode": "",
                "master_transitions": "",
                "masterip": "",
                "uptime": "",
                "vipowner": False,
                "vmac": ""
            }
        ]
        self.HA_appliances = [self.sp1['name'], self.sp2['name']]
        self.subinterface_ip = self.drive_data['subinterface_ip'][0]
        self.subinterface_nh =  self.drive_data['subinterface_nexthop'][0]
        self.tg_subinterface_ip =  self.drive_data['tg_subinterface_ip'][0]
        self.ha_v6_ip_1 = self.drive_data['HA_interface_v6_ips'][0]
        self.ha_v6_ip_5 = self.drive_data['HA_interface_v6_ips'][1]
        self.ha_v6_ip_9 = self.drive_data['HA_interface_v6_ips'][2]
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def verify_vrrp_state(self, nepk, expected_mode, expected_state='Up', expected_vipaddr=None):
        """
        Verify VRRP mode and state for a given nepk, retrying up to 10 times with 10s interval.
        :param nepk: Appliance NEPK id
        :param expected_mode: Expected VRRP mode (e.g., 'master', 'backup')
        :param expected_state: Expected VRRP state (e.g., 'Up', 'Down')
        :param expected_vipaddr: (Optional) Expected VIP address
        """
        import time
        self.step.genStep(f'Verify VRRP for appliance NEPK {nepk} from Orchestrator')
        mode_matched = False
        vrrp_entry = None
        for attempt in range(10):
            vrrp_data = getGmsRestSession(GmsRestURL.GMS_VRRP_NEPK % (nepk, 'false'))
            self.step.genInfo(f'vrrp_data: {vrrp_data}')
            assert_true(len(vrrp_data) >= 1, "No VRRP data found")
            vrrp_entry = vrrp_data[0]
            self.step.genInfo(f'vrrp mode: {vrrp_entry["mode"]}')
            self.step.genInfo(f'vrrp state: {vrrp_entry["enable"]}')
            if vrrp_entry['mode'] == expected_mode:
                mode_matched = True
                break
            time.sleep(10)
        assert_true(mode_matched, f"Expected mode {expected_mode}, got {vrrp_entry['mode']}")
        assert_true(vrrp_entry['enable'] == expected_state,
                    f"Expected state {expected_state}, got {vrrp_entry['enable']}")
        if expected_vipaddr:
            assert_true(str(vrrp_entry['vipaddr']) == str(expected_vipaddr),
                        f"Expected VIP {expected_vipaddr}, got {vrrp_entry['vipaddr']}")
        return vrrp_entry['mode']

    def delete_vrrp(self, nepk, data=None):
        """
        Delete VRRP configuration for the given appliance NEPK.
        :param nepk: Appliance NEPK id
        :param data: (Optional) Data to send with the delete request (default: empty list)
        """
        self.step.genStep(f"Deleting VRRP configuration from GMS for appliance NEPK {nepk}")
        if data is None:
            data = []
        self.step.genInfo(f"Request data: {data}")
        res = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % nepk, data)
        self.step.genInfo(f"Delete VRRP response: {res}")

    def down_interface(self, sp, interface):
        cmd = "interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)
        time.sleep(60)

    def up_interface(self, sp, interface):
        cmd = "no interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)
        time.sleep(60)

    def extract_ipv6_from_ping_output(self, tg_sess):
        """Extract IPv6 address from ping6 output."""
        ping_output = tg_sess.execute("ping6 -c 1 google.com")
        self.step.genInfo("Ping Output: %s" % ping_output)
        ipv6_pattern = re.compile(r'([0-9a-fA-F:]+)(?:\)|: )')
        match = ipv6_pattern.search(ping_output)
        if match:
            return match.group(1)
        return None

    def update_ipsla_with_ipv6_dns(self):
        self.post_data={
          "enableIpslaRuleOrchestration": True,
          "type": "ip-monitor",
          "destination": (lab_credentials.get('ip_3020') + ",") + lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip6_0222') + "," + lab_credentials.get('ip6_0223')),
          "keepAliveInterval": 1,
          "upThreshold": 3,
          "downThreshold": 30,
          "interval": 30,
          "samplingWindow": 300,
          "upLoss": "0",
          "downLoss": "0",
          "upLatency": "0",
          "downLatency": "0",
          "metricCombination": "metric-or",
          "routeLabelId": "1"
        }
        self.step.genStep('update default ipsla rule with ipv6 address')
        postGmsRestSession(GmsRestURL.GMS_IPSLA, self.post_data)

    def createIpv6HAgroup(self, HAdetail=None, appliance1=None, appliance2=None, haint1="lan1", haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, v6hasubnet=(lab_credentials.get('ip6_0829') + "/112"), v6mask=126, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[], wan_bandwidth_app1=4000, wan_bandwidth_app2=4000, syncintno='.164', localip=(lab_credentials.get('ip_2866')), peerip=(lab_credentials.get('ip_2867'))):
        self.step.genStep("Creating HA group")
        if appliance1 is None:
            appliance1 = self.sps[0]['name']
        if appliance2 is None:
            appliance2 = self.sps[1]['name']
        nepk1 = self.gmsrest.getAppliancesNepk(appliance1)
        nepk2 = self.gmsrest.getAppliancesNepk(appliance2)
        if HAdetail is None:
            HAdetail = {
                "0":{
                    "appliances":[
                    {
                        "nePk": str(nepk1),
                        "haIf": haint1,
                        "haSyncInfo": {
                           "haSyncInterface":haint1+ syncintno, "localIP":localip, "peerIP":peerip
                        }
                    },
                    {
                        "nePk": str(nepk2),
                        "haIf": haint2,
                        "haSyncInfo":{
                           "haSyncInterface":haint2 + syncintno, "localIP":peerip, "peerIP":localip
                        }
                    }
                    ],
                    "subnet": hasubnet,
                    "mask": mask,
                    "vlanStart": vlanstart,
                    "v6HaSubnet": v6hasubnet,
                    "v6HaMask": v6mask
               }
            }

        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        self.nepk1 = nepk1
        self.nepk2 = nepk2

        app1_deployment['sysConfig']['haIf'] = haint1
        app2_deployment['sysConfig']['haIf'] = haint2
        total_int_app1 = len(app1_deployment["modeIfs"])
        total_int_app2 = len(app2_deployment["modeIfs"])
        total_wan_int_app1 = 0
        total_wan_int_app2 = 0
        wan_labels_app1 = []
        wan_labels_app2 = []
        for intf in app1_deployment["modeIfs"]:
            if "wan" in intf["ifName"]:
                total_wan_int_app1 += 1
                wan_labels_app1.append(intf["applianceIPs"][0]["label"])
        for intf in app2_deployment["modeIfs"]:
            if "wan" in intf["ifName"]:
                total_wan_int_app2 += 1
                wan_labels_app2.append(intf["applianceIPs"][0]["label"])

        self.step.genInfo("Total WAN interfaces in App1: %s" % total_wan_int_app1)
        self.step.genInfo("Total WAN interfaces in App2: %s" % total_wan_int_app2)
        self.step.genInfo("WAN labels in App1: %s" % wan_labels_app1)
        self.step.genInfo("WAN labels in App2: %s" % wan_labels_app2)

        int_count = total_int_app1 + 1
        next_dev1 = "rtr" + str(int_count)
        for interface in app1_deployment["modeIfs"]:
            if interface["devNum"] == next_dev1:
                int_count += 1
                next_dev1 = "rtr" + str(int_count)
        next_dev2 = "rtr" + str(int_count + 1)


        if app1_wan_ha_ips == app1_lan_ha_ips == app2_wan_ha_ips == app2_lan_ha_ips == []:
            app1_wan_ha_nexthops = []
            app2_wan_ha_nexthops = []
            self.step.genInfo("print variable app1_wan_ha_nexthops: %s" % app1_wan_ha_nexthops)
            self.step.genInfo("print variable app2_wan_ha_nexthops: %s" % app2_wan_ha_nexthops)

            num_app2_wan = 1
            for i in range(total_wan_int_app1):
                # wan_ip_app2 = "169.254.1." + str(num_app2_wan)
                # wan_next_hop_app2 = "169.254.1." + str(num_app2_wan + 1)
                wan_ip_app2 = (lab_credentials.get('ip6_0828')) + str(hex(num_app2_wan)[2:])
                wan_next_hop_app2 = (lab_credentials.get('ip6_0828')) + str(hex(num_app2_wan + 1)[2:])
                self.step.genInfo("WAN IP APP2: %s" % wan_ip_app2)
                self.step.genInfo("WAN Next Hop APP2: %s" % wan_next_hop_app2)
                app2_wan_ha_ips.append(wan_ip_app2)
                app2_wan_ha_nexthops.append(wan_next_hop_app2)
                app1_lan_ha_ips.append(wan_next_hop_app2)
                num_app2_wan += 4

            num_app1_wan = num_app2_wan
            for i in range(total_wan_int_app2):
                # wan_ip_app1 = "169.254.1."+ str(num_app1_wan)
                # wan_next_hop_app1 = "169.254.1." + str(num_app1_wan + 1)
                wan_ip_app1 = (lab_credentials.get('ip6_0828')) + str(hex(num_app1_wan)[2:])
                wan_next_hop_app1 = (lab_credentials.get('ip6_0828')) + str(hex(num_app1_wan + 1)[2:])
                self.step.genInfo("WAN IP APP1: %s" % wan_ip_app1)
                self.step.genInfo("WAN Next Hop APP1: %s" % wan_next_hop_app1)
                app1_wan_ha_ips.append(wan_ip_app1)
                app1_wan_ha_nexthops.append(wan_next_hop_app1)
                app2_lan_ha_ips.append(wan_next_hop_app1)
                num_app1_wan += 4


        self.step.genInfo("App1 WAN HA IPs, NextHops and App2 LAN HA IPs:")
        self.step.genInfo(app2_wan_ha_ips)
        self.step.genInfo(app2_wan_ha_nexthops)
        self.step.genInfo(app1_lan_ha_ips)

        self.step.genInfo("App2 WAN HA IPs, NextHops and App1 LAN HA IPs:")
        self.step.genInfo(app1_wan_ha_ips)
        self.step.genInfo(app1_wan_ha_nexthops)
        self.step.genInfo(app2_lan_ha_ips)

        app_ips_app1_lan = []
        app_ips_app1_wan = []
        vlan_app1 = vlanstart

        for i in range(total_wan_int_app1):
            app_ips_app1_lan.append({"ip": app1_lan_ha_ips[i], "mask": v6mask, "wanNexthop": "", "dhcp": False, "lanSide": True, "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True, "vlan": vlan_app1, "zone":0, "vrf":0})
            vlan_app1 += 1
        app1_deployment['modeIfs'].append({"devNum": next_dev1, "ifName": haint1, "side": "lan", "applianceIPs": app_ips_app1_lan})
        #self.step.genInfo(str(app1_deployment))
        for i in range(total_wan_int_app2):
            app_ips_app1_wan.append({"ip": app1_wan_ha_ips[i], "mask": v6mask, "wanNexthop": app1_wan_ha_nexthops[i], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": wan_labels_app2[i], "harden": 0, "behindNAT": "none",
             "maxBW": {"inbound": wan_bandwidth_app2, "outbound": wan_bandwidth_app2}, "haif": True, "vlan": vlan_app1, "zone":0, "vrf":0})
            vlan_app1 += 1
        app1_deployment['modeIfs'].append({"devNum": next_dev2, "ifName": haint1, "side": "wan", "applianceIPs": app_ips_app1_wan})

        app_ips_app2_lan = []
        app_ips_app2_wan = []
        vlan_app2 = vlanstart

        int_count = total_int_app2 + 1
        next_dev1 = "rtr" + str(int_count)
        for interface in app2_deployment["modeIfs"]:
            if interface["devNum"] == next_dev1:
                int_count += 1
                next_dev1 = "rtr" + str(int_count)
        next_dev2 = "rtr" + str(int_count + 1)

        for i in range(total_wan_int_app1):
            app_ips_app2_wan.append({"ip": app2_wan_ha_ips[i], "mask": v6mask, "wanNexthop": app2_wan_ha_nexthops[i], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": wan_labels_app1[i], "harden": 0, "behindNAT": "none",
             "maxBW": {"inbound": wan_bandwidth_app1, "outbound": wan_bandwidth_app1}, "haif": True, "vlan": vlan_app2, "zone":0, "vrf":0})
            vlan_app2 += 1
        app2_deployment['modeIfs'].append({"devNum": next_dev1, "ifName": haint1, "side": "wan", "applianceIPs": app_ips_app2_wan})

        for i in range(total_wan_int_app2):
            app_ips_app2_lan.append({"ip": app2_lan_ha_ips[i], "mask": v6mask, "wanNexthop": (("0.0.0.0")), "dhcp": False,
             "lanSide": True, "wanSide": False, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {}, "haif": True, "vlan": vlan_app2,  "zone":0, "vrf":0})
            vlan_app2 += 1
        app2_deployment['modeIfs'].append({"devNum": next_dev2, "ifName": haint1, "side": "lan", "applianceIPs": app_ips_app2_lan})

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk1), app1_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk2), app2_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)
        self.step.genInfo("HA group created")

    def deleteHAgroup(self, ha_interface='lan1'):
        self.step.genStep("Deleting HA group")
        HAdetail = {}
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        index1 = []
        for ind, interface in enumerate(app1_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index1.append(ind)
        [self.old_app1_deployment['modeIfs'].pop(x) for x in index1[::-1]]
        index2 = []
        for ind, interface in enumerate(app2_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index2.append(ind)
        [self.old_app2_deployment['modeIfs'].pop(x) for x in index2[::-1]]
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1), self.old_app1_deployment)
        # time.sleep(60)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2), self.old_app2_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        self.step.genInfo("HA group deleted")

    def update_deployment_labels(self, nepk, if_name, new_label, vlan=None, wan_side=True):
        """
        Update the label for applianceIPs in deployment['modeIfs'].
        If vlan or wan_side is provided, only update entries with matching values.
        """
        self.step.genInfo("Updating label for NEPK {} on interface {} to {}".format(nepk, if_name, new_label))
        deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk)
        for ind, mode_if in enumerate(deployment.get('modeIfs', [])):
            self.step.genInfo("ifName: {}".format(mode_if.get('ifName')))
            if mode_if.get('ifName') == if_name:
                for ind1, ip_info in enumerate(mode_if.get('applianceIPs', [])):
                    self.step.genInfo("Changing label for {} {} {} interface from {} to {}".format(nepk, if_name,
                        vlan, deployment['modeIfs'][ind]['applianceIPs'][ind1]['label'], new_label))
                    if vlan:
                        if deployment['modeIfs'][ind]['applianceIPs'][ind1]['vlan'] == vlan and \
                           deployment['modeIfs'][ind]['applianceIPs'][ind1]['wanSide'] == wan_side:
                            deployment['modeIfs'][ind]['applianceIPs'][ind1]['label'] = new_label
                    else:
                        deployment['modeIfs'][ind]['applianceIPs'][ind1]['label'] = new_label
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, deployment)

    def verify_inbound_port_forwarding_rule(self, nepk, port_configuration):
        self.step.genStep("Verify inbound port forwarding rule/s configuration.")
        flag = []
        for i in range(30):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            self.step.genInfo(current_port_forwarding)
            srcSubnet = [x['srcSubnet'] for x in current_port_forwarding]
            destSubnet = [x['destSubnet'] for x in current_port_forwarding]
            destPort = [x['destPort'] for x in current_port_forwarding]
            protocol = [x['protocol'] for x in current_port_forwarding]
            comment = [x['comment'] for x in current_port_forwarding]
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if current_port_forwarding:
                for ipf_rule_ind in range(len(port_configuration)):
                    if (port_configuration[ipf_rule_ind]['srcSubnet'] == srcSubnet[ipf_rule_ind] and
                        port_configuration[ipf_rule_ind]['destSubnet'] == destSubnet[ipf_rule_ind] and
                        str(destPort[ipf_rule_ind]).startswith("120") and protocol[ipf_rule_ind] == "udp" and
                        comment[ipf_rule_ind] == "HA rule"):
                        self.step.genInfo("Expected portForwarding found {}".format(current_port_forwarding[ipf_rule_ind]))
                        flag.append(True)
            if len(flag) == len(port_configuration):
                break
            else:
                time.sleep(5)
        assert_true(all(flag), "Expected inbound port forwarding rule/s not found")
        return None

    def verify_built_in_policies(self, nepk, built_in_policies):
        self.step.genStep("Verify built-in policies configuration.")
        flag = []
        for i in range(30):
            current_policies = getGmsRestSession(GmsRestURL.BUILT_IN_POLICIES % nepk)
            self.step.genInfo(current_policies)

            for policy_ind in range(len(current_policies['entries'])):
                for policy_detail in built_in_policies:
                    if (policy_detail['priority'] == current_policies['entries'][policy_ind]['priority'] and
                        policy_detail['action'] == current_policies['entries'][policy_ind]['action']['Passthrough-Tunnel'] and
                        policy_detail['comment'] in current_policies['entries'][policy_ind]['comment']):
                        self.step.genInfo("Expected built in policies found {}".format(current_policies['entries'][policy_ind]))
                        flag.append(True)
            if len(flag) == len(built_in_policies):
                break
            else:
                time.sleep(5)
        assert_true(all(flag), "Expected built-in policies not found")
        return None

    def config_vlan_on_tg(self, tg, vlan_ip=None, intf="eth1", vlan_id=100, ipv6=True, config=True):
        if config:
            self.step.genInfo("config vlan on Tg {}".format(intf))
            # tg.execute("vconfig add eth1 {}".format(vlan_id))
            # tg.execute("ifconfig eth1.{} {}/24".format(vlan_id, vlan_ip))
            tg.execute("ip link add link {} name {}.{} type vlan id {}".format(intf, intf, vlan_id, vlan_id))
            tg.execute("ip link set {}.{} up".format(intf, vlan_id))
            if ipv6:
                tg.execute("ip -6 addr add {}/64 dev {}.{}".format(vlan_ip, intf, vlan_id))
            else:
                tg.execute("ip addr add {}/24 dev {}.{}".format(vlan_ip, intf, vlan_id))
        else:
            self.step.genInfo("Delete vlan on Tg {}".format(intf))
            tg.execute("ip link delete {}.{}".format(intf, vlan_id))

    def config_vrrp(self, nepk, vrrp_data=None):
        self.step.genStep("Config VRRP on GMS with nepk id: {}".format(nepk))
        self.step.genInfo("vrrp_data: %s" % vrrp_data)
        res_add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % nepk, vrrp_data)
        self.step.genInfo(res_add_vrrp)

    def config_dhcpv6_on_appliance_wan1(self,sp, label=None, fw_mode=None,sub_interface=False):
        self.step.genInfo("Enable DHCPv6 on ECVA wna1")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        if label:
            int_labels = applianceGetBySp(RestURL.INTERFACES_LABELS, sp)
            for label_id, label_name in list(int_labels["wan"].items()):
                if label == label_name:
                    app1_deployment["modeIfs"][2]["applianceIPs"][0]["label"] = str(label_id)
                    break
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['wanNexthop'] = ('::')
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['ip'] = ('::')
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['dhcp'] = True
        app1_deployment["modeIfs"][2]["applianceIPs"][0]['version'] = 6
        if fw_mode != None:
            if fw_mode == "Statefull":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 2
            if fw_mode == "Statefull+SNAT":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 3
            if fw_mode == "Harden":
                app1_deployment["modeIfs"][2]["applianceIPs"][0]["harden"] = 1

        if sub_interface == True:
            sub_int = {
              "ip": ("::"),
              "mask": "",
              "wanNexthop": ("::"),
              "dhcp": True,
              "lanSide": False,
              "wanSide": True,
              "label": "",
              "harden": 0,
              "behindNAT": "none",
              "maxBW": {
                "outbound": 4000
              },
              "zone": 0,
              "comment": "",
              "vrf": 0,
              "version": 6,
              "vlan": "100"
            }
            app1_deployment["modeIfs"][2]["applianceIPs"].append(sub_int)
        self.step.genInfo(app1_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, sp)
        time.sleep(30)

    def config_alais_intf_on_tg_wanem(self, sess, alias_ip, alias_intf_id, action="add", ipv4=True,intf="eth1"):

        self.step.genStep("Add/Del alias interfaces in TG's")
        if ipv4 == True:
            alias_ip = alias_ip + "/24"
            if action == "add":
                cmd = "ifconfig %s:%s %s up" % (intf,alias_intf_id, alias_ip)
                sess.execute(cmd)
            else:
                if action == "del":
                    cmd = "ifconfig %s:%s %s down" % (intf,alias_intf_id, alias_ip)
                    sess.execute(cmd)
        else:
            alias_ip = alias_ip + "/64"
            if action == "add":
                cmd ="ip addr add %s dev %s:%s" % (alias_ip, intf, alias_intf_id)
                sess.execute(cmd)
            else:
                if action == "del":
                    cmd ="ip addr del %s dev %s:%s" % (alias_ip, intf, alias_intf_id)
                    sess.execute(cmd)
            #ip addr add <ip_address>/mask dev eth1:1
    def config_sub_int_on_tg_or_wanem(self,sess,sub_ip,sub_intf_id,action="add",vlan=0,ipv4=True,intf="eth1"):

        self.step.genStep("Add/Del vlan interfaces in TG's")
        if ipv4 == True:
            if action == "add":
                cmd = "ip link add link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = (("ifconfig %s %s netmask 255.255.255.0")) % (sub_intf_id, sub_ip)
            elif action == "del":
                cmd = "ip link del link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = ((" ifconfig %s %s netmask 255.255.255.0")) % (sub_intf_id, sub_ip)
        else:
            if action == "add":
                cmd = "ip link add link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = "ifconfig %s inet6 add %s/64" % (sub_intf_id, sub_ip)
                cmd2 = "ifconfig %s up" % sub_intf_id
            elif action == "del":
                cmd = "ip link del link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = "ifconfig %s inet6 del %s" % (sub_intf_id, sub_ip)
        self.step.genStep(cmd)
        sess.execute(cmd)
        self.step.genStep(cmd1)
        sess.execute(cmd1)
        if action == "add" and ipv4 == False:
            self.step.genStep(cmd2)
            sess.execute(cmd2)

    def restore_deployment(self,sp=None,deployment=None):
        if sp is None:
            sp = self.sps[0]
        if deployment is None:
            deployment = self.deep_app1_deployment


        appliancePostBySp(RestURL.DEPLOYMENT, deployment, sp)



    def config_static_ip_on_wan_intf(self, sps, ip, mask, ip_next_hop, app1_deployment, if_name):
        for i, dep_ifaces in enumerate(
                app1_deployment["modeIfs"]):  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if if_name == dep_ifaces["ifName"]:
                # dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                dep_ifaces["applianceIPs"][0]['ip'] = ip
                dep_ifaces["applianceIPs"][0]['wanNexthop'] = ip_next_hop
                dep_ifaces["applianceIPs"][0]['mask'] = mask
                new_dep = []
                new_dep.append(dep_ifaces["applianceIPs"][0])
                app1_deployment["modeIfs"][i]['applianceIPs'] = new_dep
                break

        logging.info("Deployment data to post %s" % app1_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, sps)

    def verify_fw_mode_on_interface(self, sps, interface, fw_mode,intf_id=0):
        """
        Verify the firewall mode on the interface
        :param sps: sps
        :param interface: interface
        :param fw_mode: firewall mode
        :return: None
        """
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for i, dep_ifaces in enumerate(deployment["modeIfs"]):
            if interface == dep_ifaces["ifName"]:
                assert_true(self.fwmode_ids[fw_mode] == dep_ifaces["applianceIPs"][intf_id]["harden"],
                    "Excepted Firewall mode not set on interface %s" % interface)

    def configure_port_forwarding(self, nepk, port_configuration):

        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)

    def check_ipsla_created(self,expected=True,sp=None, intf=None, label =None,expected_status="Up", loop=5, interval=30):
        if sp is None:
            sp = self.sps[0]
        self.step.genStep("Verifying IPSLA status on %s" % sp['name'])
        iter = 1
        loop_flag = True
        time.sleep(interval)
        ipsla_status = {}
        while iter < loop and loop_flag is True:
            ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
            self.step.genInfo(str(ipsla_data))

            if not ipsla_data:
                if expected:
                    iter += 1
                    time.sleep(interval)
                    self.step.genInfo("Looping--%s.. No IPSLA rules seen yet" % iter)
                    continue
                else:
                    self.step.genInfo("no ipsla rules seen in %s" % sp['name'])
                    break
            else:
                for mgr, ipsla_detail in list(ipsla_data.items()):
                    oper_type_str = ipsla_detail['oper_type_str']
                    assert_true("Port %s tunnel N/A label %s" % (intf,label) in oper_type_str, "IPSLA rule is not created for intf")
                    iter += 1
                    break
                break

        self.step.genInfo("IPSLA status for Hpe sse tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))

    def check_ipsla_state(self, sp=None, dest_tunnel=None, expected_status="Up", loop=10, interval=30):

        if sp is None:
            sp = self.sps[0]
        self.step.genStep("Verifying IPSLA status on %s" % sp['name'])
        iter = 1
        loop_flag = True
        time.sleep(interval)
        ipsla_status = {}
        while iter < loop and loop_flag is True:
            ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
            self.step.genInfo(str(ipsla_data))
            if not ipsla_data:
                iter += 1
                time.sleep(interval)
                self.step.genInfo("Looping--%s.. No IPSLA rules seen yet" % iter)
                continue
            for mgr, ipsla_detail in list(ipsla_data.items()):
                if ipsla_detail['curr_status_detail'] == 'Pending 1st Poll':
                    time.sleep(interval)
                    ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
                    continue
            time.sleep(30)
            for mgr, ipsla_detail in list(ipsla_data.items()):
                tunnel_name = ipsla_detail['up_action_type'].split()[3]
                if dest_tunnel is None:
                    ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                else:
                    if dest_tunnel in ipsla_detail['up_action_type']:
                        ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                        break
            loop_flag = False
            for tunnel, status in list(ipsla_status.items()):
                if expected_status != status:
                    self.step.genInfo("Looping..Waiting for all IPSLA to be in %s state" % expected_status)
                    loop_flag = True
                    iter += 1
                    time.sleep(interval)
                    break
        assert len(ipsla_data) > 0, "No IPSLA rules found in %s" % sp['name']
        for tunnel, status in list(ipsla_status.items()):
            assert status == expected_status, "IPSLA for tunnel %s status is not in %s state in %s" % (tunnel, expected_status, sp['name'])
        self.step.genInfo("IPSLA status of tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))


        # sess.execute('ip-tracking operation %s attributes type=%s;port-label=%s' % (self.opr_vrrp_monitor, self.monitor_type, self.monitor_label_port))
        # time.sleep(2)

    def getIPTrackingStatus(self):
        sess = self.spsessions[0]

        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")
    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Down' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Down over 30 times.")
    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        if self.mgr_port_monitor:
            mgr_monitor = self.mgr_port_monitor
            opr_monitor = self.opr_port_monitor
        elif self.mgr_ip_monitor:
            mgr_monitor = self.mgr_ip_monitor
            opr_monitor = self.opr_ip_monitor
        else:
            mgr_monitor = self.mgr_vrrp_monitor
            opr_monitor = self.opr_vrrp_monitor

        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        if self.attributes_type == 'tun-up':
            sess.execute('no ip-tracking action %s' % self.up_action)
        if self.up_action == 'UP_ACTION_tun-up_6':
            sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % mgr_monitor)
        sess.execute('no ip-tracking operation %s' % opr_monitor)
        time.sleep(10)

    def verifyAlarms(self, sp=None):
        self.step.genStep("Verify IPsla alarms are generated")
        alarms = self.spsessions[0].execute("show alarms outstanding")

        msg = "An IP SLA monitor is in the Down state"
        if msg in alarms:
            return True
        return False

    def config_dhcp_ip_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, version=6, label=None, fw_mode='Stateful+SNAT', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "dhcpv6" if version == 6 else "dhcpv4"

        if vlan:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    wan_intf_exists = True
                    for appIp in modeIf["applianceIPs"]:
                        if vlan == appIp.get('vlan'):
                            self.step.genStep("Configuring vlan %s on %s interface with the %s ip." % (vlan, wan_intf, intf_mode))
                            vlan_exists = True
                            appIp['ip'] = ""
                            appIp.pop('mask', None)
                            appIp['wanNexthop'] = ""
                            appIp['dhcp'] = True
                            appIp['version'] = version
                            appIp['intf_mode'] = intf_mode
                            appIp['maxBW']['outbound'] = bw
                            appIp['label'] = "" if not label else str(
                                self.get_label_id(sp, "wan", label_name=label))
                            appIp["harden"] = self.get_fwmode_id(fw_mode)
                            break
                    break
            assert wan_intf_exists, "Wan interface %s is not existed to config vlan with id %s." % (wan_intf, vlan)
            if not vlan_exists:
                sub_intf = {'ip': "",
                            'wanNexthop': "",
                            'dhcp': True,
                            'version': version,
                            'intf_mode': intf_mode,
                            'label': "" if not label else str(self.get_label_id(sp, "wan", label_name=label)),
                            'harden': self.get_fwmode_id(fw_mode)}
                sub_intf['maxBW']['outbound'] = bw
                self.step.genStep("Configuring vlan %s on %s interface with the %s ip." % (vlan, wan_intf, intf_mode))
                modeIf["applianceIPs"].append(sub_intf)

        else:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    self.step.genStep("Configuring '%s' interface with the %s ip." % (wan_intf, intf_mode))
                    modeIf["applianceIPs"][0]['ip'] = ""
                    modeIf["applianceIPs"][0].pop('mask', None)
                    modeIf["applianceIPs"][0]['wanNexthop'] = ""
                    modeIf["applianceIPs"][0]['dhcp'] = True
                    modeIf["applianceIPs"][0]['version'] = version
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = "" if not label else str(self.get_label_id(sp, "wan", label_name=label))
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)
                    if len(modeIf["applianceIPs"]) > 1:
                        modeIf["applianceIPs"].pop(1)

                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    # def get_label_id(self, sp, interface_type=None, label_name=None):
    #     '''
    #     This method is used to get the label id from label name and interface type
    #     :param sp:
    #     :param interface_type: interface type eg. lan/wan
    #     :param label_name: label name eg. "Data"/"MPLS1"
    #     '''
    #     label = None
    #     assert interface_type is not None, "interface type can't be None"
    #     tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
    #     lan_labels = applianceGetBySp(tail_url, sp)
    #     for lab_id, lab_name in list(lan_labels.items()):
    #         if lab_name == label_name:
    #             label_id = lab_id
    #             break
    #     return label_id

    def get_fwmode_id(self, fw_mode):
        fwmode_ids = {"Allow All": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "Stateful+SNAT": 3}
        assert fw_mode in fwmode_ids, "Fwmode %s is not a valid mode, please use any fwmode from the list %s." % (fw_mode, list(fwmode_ids.keys()))
        return fwmode_ids[fw_mode]

    def configVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "holddown": 10,
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id'],
                    "version": exp_vrrp['version'],
                    "mode": "",
                    "master_transitions": "",
                    "masterip": ("::"),
                    "uptime": "",
                    "vipowner": False, "vmac": ""
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            # if self.vrrp_rest_type == 'gms':
            #     add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            # else:
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def deleteVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            # if self.vrrp_rest_type == 'gms':
            #     add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            # else:
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def add_label(self, lan_label=None, wan_label=None):
        self.step.genInfo("Configure label on GMS")
        self.step.genInfo("update lan labels: {}".format(lan_label))
        self.step.genInfo("update wan labels: {}".format(wan_label))
        data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        if lan_label:
            data["lan"].update(lan_label)
            self.step.genInfo(data)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        elif wan_label:
            wan_label_ids = [id for id in data['wan']]
            wan_label_list = [data['wan'][i]["name"] for i in wan_label_ids]
            new_wan_labe_id = [i for i in wan_label]
            if wan_label[new_wan_labe_id[0]]["name"] not in wan_label_list:
                data["wan"].update(wan_label)
                self.step.genInfo("Wan label {} added".format(wan_label[new_wan_labe_id[0]]["name"]))
                self.step.genInfo(data)
                postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
            else:
                self.step.genInfo(data)
                self.step.genInfo("{} Label already present".format(wan_label[new_wan_labe_id[0]]["name"]))
    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_iface_ids(self, spsession,ip="ipv4"):
        """
        :param ids:(str) ids of interfaces
            Eg: "2 4 6"
        :param tunbug_res:(str) tunbug not1 command result
        :return:(list)interface names



        """
        tunbug_res = spsession.execute("tunbug not1")
        if ip == "ipv4":
            ids = re.findall(r'Primary list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        else:
            ids = re.findall(r'IPv6 Primary list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        for i in range(20):
            # dict([(id,iface1), (id,iface2)])
            if ip == "ipv4":
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+:1)", tunbug_res))
            else:
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+)", tunbug_res))
            try:
                interfaces = [ids_ifaces[key] for key in ids.split()]
                break
            except KeyError as missed_id:
                self.step.genInfo("id not found so running tunbug agaian, Exception: key error: " + str(missed_id))
                time.sleep(60)
                tunbug_res = spsession.execute("tunbug not1")
        self.step.genInfo("Result of ids and interface: " + str(interfaces))
        return interfaces

    def get_internal_subnets(self, value="ipv6", segment=None,nonDefaultRoutes=False):
        '''
        This method gets the internal subnets in BIO
        '''
        self.step.genStep("Get the internal subnets in BIO config")
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if segment == None:
            self.step.genInfo(data[value])
            return data[value]
        elif nonDefaultRoutes:
            return data["nonDefaultRoutes"]
        else:
            self.step.genInfo(data["segmentIpv6"])
            return data["segmentIpv6"]

    def modify_internal_subnets(self, value="ipv6", subnet_to_add=None, subnet_to_remove=None, segment=None,
                                nonDefaultRoutes=False):
        '''
        This method modifies the internal subnet in BIO
        value: "ipv4"/"ipv6"
        subnet_to_add: subnet to be added in internal subnet under value(ipv4/ipv6) list
        subnet_to_remove: subnet to be removed in internal subnet under value(ipv4/ipv6) list
        '''
        self.step.genStep("Modify the internal subnets in BIO config")
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if subnet_to_add and segment == None:
            self.step.genStep("Adding new subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_add:
                    if subnet not in subnets_list:
                        subnets_list.append(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        if subnet_to_remove and segment == None:
            self.step.genStep("Removing subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_remove:
                    if subnet in subnets_list:
                        subnets_list.remove(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        if segment and subnet_to_add:
            # "segmentIpv6

            subnets_list = [x for x in data["segmentIpv6"]]
            for subnet in subnet_to_add:
                if segment == "Default":
                    self.step.genStep("Adding new subnet in internal subnets with segment default")
                    subnet1 = '0' + ':' + subnet
                else:
                    self.step.genStep("Adding new subnet in internal subnets with segment %s" % segment)
                    subnet1 = str(self.get_segment_id(segment=segment)) + ':' + subnet
                if subnet1 not in subnets_list:
                    subnets_list.append(subnet1)
            self.step.genInfo(subnets_list)
            data["segmentIpv6"] = subnets_list
            data["nonDefaultRoutes"] = False
        if segment and subnet_to_remove:
            subnets_list = [x for x in data["segmentIpv6"]]
            for subnet in subnet_to_remove:
                if segment == "Default":
                    self.step.genStep("removing subnet in internal subnets with segment default")
                    subnet2 = '0' + ':' + subnet
                else:
                    self.step.genStep("removing subnet in internal subnets with segment %s" % segment)
                    subnet2 = str(self.get_segment_id(segment=segment)) + ':' + subnet
                if subnet2 in subnets_list:
                    subnets_list.remove(subnet2)
            self.step.genInfo(subnets_list)
            data["segmentIpv6"] = subnets_list
        if nonDefaultRoutes:
            data["nonDefaultRoutes"] = True
        # del data["segmentedIpv6Enabled"]
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, data)
        self.step.genInfo("Waiting for internal subnets to get applied to appliances")


    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids


    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.after()
            self.abortTraffic()
            self.resetFlows()
            # for src_sess in self.all_src_sess:
            #     src_sess.close()
            # for dst_sess in self.all_dst_sess:
            #     dst_sess.close()
            # self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_sp1[0],
            #                            dst_segment=self.vrfs_sp2[0], action="deny")
            # self.deleteIntersegment_DNAT(segment=self.src_segment)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def verifyTunnelsUpCount(self, sp, expected_tunnels, mode='ipsec_udp', port=None, expected_up_tunnels=None):
        if expected_up_tunnels is None:
            expected_up_tunnels = expected_tunnels
        self.step.genStep("Expected tunnels count: {}, Expected tunnels UP count: {}".format(expected_tunnels,
                                                                                                 expected_up_tunnels))
        for index in range(30):
            self.step.genInfo("Loop [{}]".format(index))
            tunnel_ids = applianceGetBySp(RestURL.TUNNELALLIDS, sp)
            tunnels = list(filter(lambda x: x.startswith("tunnel_"), tunnel_ids))
            tun_up = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, sp)
            if len(tunnels) == expected_tunnels:
                count1 = 0
                for i in tun_up.values():
                    if 'Up' in i['oper']:
                        count1 += 1
                if count1 == expected_up_tunnels:
                    tun_ipsec = appliancePostBySp(RestURL.GETMULTIPLETUNNELS, tunnels, sp)
                    count2 = 0
                    count3 = 0
                    for i in tun_ipsec.values():
                        if mode == i['mode']:
                            if port:
                                if str(port) == i['ipsec_udp_dport'] == i['ipsec_udp_sport']:
                                    count2 += 1
                            else:
                                count2 += 1
                        elif 'ipsec' == i['mode']:
                            count3 += 1
                    if count2 == expected_tunnels:
                        self.step.genInfo(tun_up)
                        break
                    if count3 > 0:
                        assert_equal(count3, 0,
                                     "IPsec tunnels create, change tunnel setting to create ipsec udp tunnels")
            time.sleep(20)
        if count2 == expected_tunnels:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))
            return tunnels
        else:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))

    def get_third_party_tunnels(self, nepk_id):
        self.step.genInfo("Get Thirdparty tunnels for nepk-id: {}".format(nepk_id))
        all_tunnels = getGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_IDS % nepk_id)
        all_pt_tunnels = [tun for tun in all_tunnels if 'Passthrough_' in tun]
        return postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_CONFIG % nepk_id, all_pt_tunnels)

    def verify_pt_third_party_tunnels(self, nepk_id, pt_tunnel="all", state="up"):
        self.step.genInfo("Get third party tunnels status {} for nepk id: {}".format(state, nepk_id))
        for index in range(30):
            flag = False
            self.step.genInfo("Loop [{}]".format(index))
            cur_timestamp = int(time.time())
            all_tunnels = getGmsRestSession(GmsRestURL.GMS_TUNNEL_PASSTHROUGH_TUNNELS_IDS % (nepk_id, cur_timestamp))
            all_pt_tunnels = [tun for tun in all_tunnels if 'passThrough_' in tun]
            pt_tun_config = postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_CONFIG % nepk_id, all_pt_tunnels)
            pt_tun_state = postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_STATE % nepk_id, all_pt_tunnels)
            if pt_tunnel == "all":
                return pt_tun_config
            else:
                for ind, val in enumerate(all_pt_tunnels):
                    if pt_tun_config[val]['alias'] == pt_tunnel and state in pt_tun_state[val]['oper'].lower():
                        flag = True
            if flag:
                self.step.genInfo("{} tunnel {}".format(pt_tunnel, state))
                break
            else:
                time.sleep(10)
                continue
        return None

    def addSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Adding Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

        if policy:
            policy_data = policy
        else:
            src_seg_id = 0 if src_segment == "Default" else self.get_segment_id(src_segment)
            dst_seg_id = 0 if dst_segment == "Default" else self.get_segment_id(dst_segment)
            map = str(src_seg_id) + "_" + str(dst_seg_id)
            existing_data = getGmsRestSession(GmsRestURL.VRF_SECURITY_POLICY_MAP % map)
            data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}}, "options": {"merge": False, "templateApply": False}}
            src_zone_id = self.get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            data1 = {
                from_to: {
                    "prio": {
                        priority: {
                            "match": {'acl': acl},
                            "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': action}
                        },
                        "65535": {
                            "match": {},
                            "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': 'deny'}
                        }
                    }
                }
            }
            if existing_data['data'] == None:
                data['data']['map1'] = data1
                policy_data = data
            else:
                # if from_to in existing_data['data']['map1'].keys():
                existing_data['data']['map1'].update(data1)
                policy_data = existing_data
        postGmsRestSession(GmsRestURL.VRF_SECURITY_POLICY_MAP % map, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule added from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def deleteSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Deleting Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        if policy is None:
            src_zone_id = self. get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                          "data": {
                            "map1": {
                              from_to: {
                                "prio": {
                                  "65535": {
                                    "match": {},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': 'deny'}
                                  }
                                }
                              }
                            }
                          },
                          "settings": {"map1": {"logging": {"imp_fw_drop": "2"}}},
                          "options": {"merge": False, "templateApply": False}
                        }
        else:
            if policy.lower() == 'default':
                policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}}, "options": {"merge": False, "templateApply": False}}
            else:
                policy_data = policy
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule deleted from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def get_zone_id_vrf(self, segment_name='Default', zone_name='Default'):
        """
        This method is used to get the zone id from zone name and segment name
        """
        self.step.genStep("Get zone id for zone name: {} in segment: {}".format(zone_name, segment_name))
        seg_zone_maps = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        zone_id = None
        for i in seg_zone_maps:
            if i["vrfName"] == segment_name and i["zoneName"] == zone_name:
                zone_id = i["zoneId"]
                break
        return zone_id

    def add_protection_profile(self, sp_nepk, data=None, profile_name="FFP_test1", segment=None, zone=None, zone_id=None):
        if zone_id is None:
            zone_id = self.get_zone_id_vrf(segment_name=segment, zone_name=zone)
        if data is None:
            data = {
                "profiles":[{
                    "self":0,
                    "discard_non_syn_tcp":True,
                    "dpi_app_verify":True,
                    "enable":True,
                    "ftp_bounce_attack":True,
                    "ftp_fake_client_attack":True,
                    "icmp_verify":True,
                    "is_asymmetric":False,
                    "profile_name": profile_name,
                    "rst_verify":True,
                    "spoof_check":True,
                    "strict_3way_tcp":True,
                    "udp_verify":True,
                    "whitelist":"",
                    "blacklist":"",
                    "aggr_age_time":20,
                    "ip_option_deny":"",
                    "ip6_extension_deny":"",
                    "blacklist_time":900,
                    "embryonic_time":30,
                    "embryonic_non_tcp_time":60,
                    "preset_threshold_type":"loose",
                    "tid":{
                        "0":{
                            "self":"0",
                            "enable":True,
                            "classification":"source-ip",
                            "metric":"concurrent-flows",
                            "protocol":"all",
                            "min_value_percent":3,
                            "min_action":"log",
                            "max_value_percent":4,
                            "max_action":"drop-excess",
                            "is_custom_type":False,
                            "min_label":"custom",
                            "max_label":"custom"
                        },
                        "1":{
                            "self":"1",
                            "enable":True,
                            "classification":"source-ip",
                            "metric":"new-flows",
                            "protocol":"all",
                            "min_value_percent":0.6,
                            "min_action":"log",
                            "max_value_percent":0.9,
                            "max_action":"aggressive-ageing",
                            "is_custom_type":False,
                            "min_label":"custom",
                            "max_label":"custom"
                        },
                        "2":{
                            "self":"2",
                            "enable":True,
                            "classification":"source-ip",
                            "metric":"embryonic-flows",
                            "protocol":"all",
                            "min_value_percent":0.9,
                            "min_action":"log",
                            "max_value_percent":1.4,
                            "max_action":"aggressive-ageing",
                            "is_custom_type":False,
                            "min_label":"custom",
                            "max_label":"custom"
                        },
                        "3":{
                            "self":"3",
                            "enable":True,
                            "classification":"aggregate",
                            "metric":"concurrent-flows",
                            "protocol":"all",
                            "min_value_percent":25,
                            "min_action":"aggressive-ageing",
                            "max_value_percent":50,
                            "max_action":"drop-excess",
                            "is_custom_type":False,
                            "min_label":"custom",
                            "max_label":"custom"
                        },
                        "4":{
                            "self":"4",
                            "enable":True,
                            "classification":"aggregate",
                            "metric":"embryonic-two-way-flows",
                            "protocol":"tcp",
                            "min_value_percent":5,
                            "min_action":"log",
                            "max_value_percent":10,
                            "max_action":"syn-cookie",
                            "is_custom_type":False,
                            "min_label":"custom",
                            "max_label":"custom"
                        }
                    },
                    "comment":"",
                    "share_committed_burst":True,
                    "apply_internal_ip_reputation":False,
                    "internal_ip_reputation_bad_action":"drop-excess",
                    "apply_external_ip_reputation":False,
                    "external_ip_reputation_bad_action":"drop-excess"
                    }
                ],
                "profileMaps":[{
                    "zone_id": int(zone_id),
                    "profile_name": profile_name,
                    "stats_export":True
                }],
                "addos_settings":{
                    "baseline":{
                        "baseline_cycle_interval":8,
                        "baseline_min_max_delta":90,
                        "enable":0,
                        "method_type":"percentile",
                        "method_value":95,
                        "training_period":14,
                        "training_period_done":False,
                        "training_period_etime":0,
                        "training_period_stime":0
                    },
                    "smart_burst":{
                        "baseline_percent_headroom":20,
                        "enable":False,
                        "excess_burst_credit_period":30,
                        "min_reserve_capacity_limit_percent":20,
                        "per_source_bc_limit_percent":50,
                        "reserve_capacity_distribution":"proportional",
                        "tcp_inactive_timeout":300
                    }
                },
                "internal_ip_reputation":{
                    "bad_session_count":20,
                    "enable":False,
                    "good_session_count":20
                }
            }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk, data)

    def delete_protection_profile(self, sp_nepk):
        data = {"profiles": [], "profileMaps": []}
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk, data)

    def get_firewall_protection_profile(self, sp_nepk):
        ts = int(datetime.now().timestamp())
        profile = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE_GET % (sp_nepk, ts))
        logger.info(profile)
        return profile

    def add_firewall_protection_profile_mapping(self, sp_nepk, profile_maps=None):
        if profile_maps is None:
            profile_maps = []
        data = self.get_firewall_protection_profile(sp_nepk)
        data["profileMaps"] = [
            {"zone_id": zone_id, "profile_name": profile_name}
            for zone_id, profile_name in profile_maps
        ]
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk, data)

    def config_hub(self):
        self.step.genStep("configure edge ha ecva and ecvb appliance as hub and ecvc and ecvd as spoke")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[0], post_data={"id": self.nepks[0], "networkRole": 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[1], post_data={"id": self.nepks[1], "networkRole": 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[2], post_data={"id": self.nepks[2], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[3], post_data={"id": self.nepks[3], "networkRole": 0})

    def unconfig_hub(self):
        self.step.genStep("Unconfigure edge ha ecva and ecvb appliance as hub and ecvc and ecvd as spoke")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[0], post_data={"id": self.nepks[0], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[1], post_data={"id": self.nepks[1], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[2], post_data={"id": self.nepks[2], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[3], post_data={"id": self.nepks[3], "networkRole": 0})

    def create_zones(self, zone_names=[]):
        n_zones = {}
        next_id = getGmsRestSession(GmsRestURL.ZONES_NEXT_ID)['nextId']
        for zone in zone_names:
            n_zones[str(next_id)] = {'name': zone}
            next_id += 1
        postGmsRestSession(GmsRestURL.ZONES, n_zones)
        time.sleep(60)

    def remove_zones(self):
        zone_data = {}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        self.nextId_data = {
            "nextId": 1
        }
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        time.sleep(120)

    def zones_eeenable(self):
        data = {"enable": True}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, data)
        time.sleep(120)
