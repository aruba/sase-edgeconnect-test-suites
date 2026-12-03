import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class DevtestVxoaHaOverlayTemp(SystemVxoaVRFTemp, FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Clean overlay related configuration
    2. Configure HA if not
    3. Configure internal subnet
    4. Create overlay and apply, verify related tunnels created
    5. Send traffic on tgb to tga, Check traffic is right
    6. Send PT traffic on tga, Check traffic is right
    7. Clean all configuration
    author: ytan
    """
    def setUp(self):
        self.vrf_init()

        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]

        self.flow_src_ip1 = self.tb_params['TGA2-ETH1']
        self.flow_src_ip2 = self.tb_params['TGA1-ETH1']
        self.flow_dst_ip1 = self.tb_params['TGC2-ETH1']
        self.flow_dst_ip2 = self.tb_params['TGC1-ETH1']
        self.dnat_dest_ip1 = '.'.join(self.tb_params['TGC2-ETH1'].split(".")[:3]) + ".0/24"
        self.dnat_dest_ip2 = '.'.join(self.tb_params['TGC1-ETH1'].split(".")[:3]) + ".0/24"
        self.dnat_dest_ip3 = '.'.join(self.tb_params['TGA1-ETH1'].split(".")[:3]) + ".0/24"
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)

        self.sp_names = [sp['name'] for sp in self.sps]
        self.sps.pop()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.tb = GmsTestGlobals.getTestbed().name
        self.allspsessions.pop()
        self.spsessions = self.allspsessions
        self.fCli = FlowsCli()
        self.bonding_policy = 1
        self.tgs = [self.tgs[1], self.tgs[3]]
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()
        self.ol_name = "yotan_HA"
        self.step.genStep("Remove old overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels(["MPLS1", "INET1", "LTE", "Voice", "Data", "MPLS2", "INET2"])
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond9000 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0386')))
        self.vxoa55835 = 0
        self.ha_link = 'lan1'
        self.HA_appliances = [self.sp_names[0], self.sp_names[1]]
        self.skip_errors = False
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].lower().endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].lower().endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].lower().endswith('c')][0]['id']
        self.nepks = [a_ne, b_ne, c_ne]
        self.MPLS1_tunnel = "to_%s_MPLS1-MPLS1"
        self.INET1_tunnel = "to_%s_INET1-INET1"
        self.Passthrough_INET1 = "Passthrough_INET1_%s"
        self.wanem_mpls = "eth2"
        self.vrrp_ab_ip = self.tb_params['VRRP_AB-IP']
        self.tg_mgmt0_gatway = self.tb_params['MGMT0-GATEWAY']
        self.nated_ip = self.getNetworkInterfaces(a_ne)['wan1']
        self.ecva_wan0 = self.tb_params['ECVA-WAN0'] + "/32"
        self.ecva_lan0_subnet = '.'.join(self.tb_params['ECVA-LAN0'].split(".")[:3]) + ".0/24"
        self.nepk1 = self.nepks[0]
        self.nepk2 = self.nepks[1]

        self.app1_labels = self.drive_data['app1_labels']
        self.app2_labels = self.drive_data['app2_labels']
        self.app3_labels = self.drive_data['app3_labels']
        self.app1_fwmodes = self.drive_data['app1_fwmodes']
        self.app2_fwmodes = self.drive_data['app2_fwmodes']
        self.app3_fwmodes = self.drive_data['app3_fwmodes']
        self.app1_interfaces = self.drive_data['app1_interfaces']
        self.app2_interfaces = self.drive_data['app2_interfaces']
        self.app3_interfaces = self.drive_data['app3_interfaces']
        self.app1_zones = self.drive_data['app1_zones']
        self.app2_zones = self.drive_data['app2_zones']
        self.app3_zones = self.drive_data['app3_zones']

        self.vrrp_rest_type = 'gms'
        self.ecva_vrrp_prio = int(self.drive_data['ecva_vrrp_priority'][0])
        self.ecvb_vrrp_prio = int(self.drive_data['ecvb_vrrp_priority'][0])
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_ab_ip,
                    "adv_timer": 1,
                    "priority": self.ecva_vrrp_prio,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_ab_ip,
                    "adv_timer": 1,
                    "priority": self.ecvb_vrrp_prio,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }

        time.sleep(10)
        self.init()
        self.step.genInfo("Completed Initial setup")

    def init(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    def addSubnet(self):
        self.spsessions[0].execute("system auto-subnet add-local-lan disable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[0].execute("subnet %s metric 30" % self.ecva_lan0_subnet)

        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")
        self.spsessions[1].execute("subnet %s metric 50" % self.ecva_lan0_subnet)

    def delSubnet(self):
        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[0].execute("no subnet %s" % self.ecva_lan0_subnet)

        self.spsessions[1].execute("system auto-subnet add-local-lan enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")
        self.spsessions[1].execute("no subnet %s" % self.ecva_lan0_subnet)

    def devtestHAVXOAOverlayTemp(self):
        self.configureHA()
        #self.configureInternalSubnet()
        time.sleep(10)

        self.addSubnet()
        self.createOverlay()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.before()
        self.configureTG()
        self.send_Traffic_Ping(self.tgs[0], self.tgs[1])
        self.verifyFlow()
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])

        if self.vxoa55835 == 1:
            self.flapHALink(self.ha_link)
            time.sleep(30)
            self.step.genStep("Verify if tunnes come up after HA Link Flap")
            self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
            self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3, loops=60, interval=15)
            self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
            self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3, loops=60, interval=15)
            self.step.genStep("Verify 6 tunnels are applied by overlay on spb.")
            self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6, loops=60, interval=15)

        self.waitForallPTTunnelsUpCheck(self.spsessions[0])
        self.send_PT_Traffic()
        self.verifyPTFlow()
        self.after()

    def flapHALink(self,ha_link):

        self.step.genStep("Flapping HA Link %s" %ha_link)
        self.spsessions[0].execute("interface %s shutdown" %ha_link)
        time.sleep(10)
        self.spsessions[0].execute("no interface %s shutdown" %ha_link)
        self.step.genStep("Sleeping for 40 Sec")
        time.sleep(40)

    def waitForallPTTunnelsup(self, spsession):
        for i in range(200):
            output = spsession.execute("show tunnel Passthrough_INET1_%s" % self.ol_name)
            if "Up - Active" in output:
                self.step.genInfo("Currently Internet PT Tunnel is up")
                return
            else:
                time.sleep(5)
                self.step.genInfo("Waiting %d seconds, Currently Internet PT Tunnel is disabled...." % (i+1) * 5)
                # if i % 20 == 0:
                #     wanemsession = createWanemCliSession(0)
                #     wanemsession.execute("service network restart", timeout=60)
                #     wanemsession.execute("service iptables restart", timeout=60)
        assert_false(True, "Wait 100 loops PT tunnel is not enable.")

    def waitForallPTTunnelsUpCheck(self, spsession, state='Up - Active'):
        for i in range(200):
            output = spsession.execute("show tunnel Passthrough_INET1_%s" % self.ol_name)
            if state in output:
                self.step.genInfo("Currently Internet PT Tunnel is up")
                return
            else:
                time.sleep(5)
                self.step.genInfo("Waiting %d seconds, Currently Internet PT Tunnel is disabled...." % (i+1) * 5)
        assert_false(True, "Wait 100 loops PT tunnel is not enable.")

    def verifyFlow(self):
        tunnel_name = ["to_%s_%s" % (self.sp_names[2], self.ol_name), self.MPLS1_tunnel % self.sp_names[2],
                       self.INET1_tunnel % self.sp_names[2]]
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
        for i in range(2):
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

        self.step.genInfo("Verify traffic is via MPLS on appliance spa.")
        time.sleep(20)
        self.verifyTunnelTraffic(1000000, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name[1]))
        self.verifyTunnelTraffic(0, self.sps[0], self.getTunnelByOverlay(self.spsessions[0], tunnel_name[2]))
        self.step.genInfo("Verify no traffic on appliance spc.")
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name[1]))
        self.verifyTunnelTraffic(0, self.sps[1], self.getTunnelByOverlay(self.spsessions[1], tunnel_name[2]))

    def __getTunnelTraffic(self, sp, tunnel):
        k1 = appliancePostBySp('stats/realtimeStats', {"type": "tunnel", "name": tunnel, "filter": "0"}, sp)
        k1_index = k1['WTX_BYTES'][0][1] + k1['OHEAD_WTX_BYTES'][0][1]
        self.step.genInfo("Instance TX bytes/second: %d." % k1_index)
        return k1_index

    def verifyTunnelTraffic(self, bytes_num, sp, tunnel_name):
        self.step.genInfo("Get traffic speed of underlay tunnel %s." % tunnel_name)
        wan_tx_speed = 0.0
        for i in range(100):
            speed = self.__getTunnelTraffic(sp, tunnel_name)
            if bytes_num == 0:
                wan_tx_speed = min(wan_tx_speed, speed * 8 / 1000.0)
                if wan_tx_speed >= 100:
                    time.sleep(2)
                    continue
                else:
                    break
            else:
                wan_tx_speed = max(wan_tx_speed, speed * 8 / 1000.0)
                if wan_tx_speed <= 200:
                    time.sleep(2)
                    continue
                else:
                    break

        self.step.genInfo("Traffic speed of underlay tunnel is %f" % wan_tx_speed)
        if bytes_num == 0:
            assert_true(wan_tx_speed < 100.0)
        else:
            assert_true(wan_tx_speed > 200.0)

    def configureTG(self):
        self.step.genInfo("Configure default route point to vrrp intf on tga.")
        self.step.genInfo("Run ip route add default via {}".format(self.vrrp_ab_ip))
        self.tgs[0]['tgsess'].execute("ip route add default via {}".format(self.vrrp_ab_ip))
        self.step.genInfo("Run ip route add default via {}".format(self.tb_params['ECVC-LAN0']))
        self.tgs[1]['tgsess'].execute("ip route add default via {}".format(self.tb_params['ECVC-LAN0']))

    def restoreConfigureTG(self):
        self.step.genInfo("Remove default route to lan0 of ecva intf on tga.")
        self.step.genInfo("Run ip route del default via {}".format(self.vrrp_ab_ip))
        self.tgs[0]['tgsess'].execute("ip route del default via {}".format(self.vrrp_ab_ip))
        self.step.genInfo("Run ip route del default via {}".format(self.tb_params['ECVC-LAN0']))
        self.tgs[1]['tgsess'].execute("ip route del default via {}".format(self.tb_params['ECVC-LAN0']))

    def send_PT_Traffic(self):
        self.tgs[0]['tgsess'].execute("killall ping")
        time.sleep(2)
        self.step.genInfo("Send ping traffic with 'nohup ping www.google.com &'")
        self.tgs[0]['tgsess'].execute("nohup ping www.google.com &")

    def verifyPTFlow(self):
        loop_times = 0
        found = False
        self.step.genInfo("Check if via passthrough tunnel and NATed")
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
            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(2)
            self.send_PT_Traffic()
        assert_true(loop_times < 5 and found == True)

    def getFlowDetailRest(self, col=17, val='2401', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]).lower() == val.lower()]
        details_list = []
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            details_list.append(details)
        return details_list

    def send_Traffic_Ping(self, server_tg, client_tg):
        self.step.genStep('Send ping traffic from TG2 to TG1.')
        pingAbort(client_tg)
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")
        self.spsessions[2].execute("active-flows reset-all")
        client_tg['tgsess'].execute("nohup ping %s -f -s 1400 &" % self.flow_src_ip2)
        time.sleep(10)

    def __parsePingFlowLogs(self, output):
        result = {}
        logs_lines = output.splitlines()
        for i, log_line in enumerate(logs_lines):
            if "packet loss" in log_line:
                # 10000 packets transmitted, 10000 received, 0% packet loss, time 19206ms
                # 10000 10000 0 19206
                number_array = re.findall("[-+]?\d+[\.]?\d*[eE]?[-+]?\d*", log_line)
                result['total_packet'] = number_array[0]
                result['lost_ratio'] = number_array[2]
                break
        return result

    # def configureInternalSubnet(self):
    #     self.step.genStep("Configure internal subnets")
    #     subnet_data = {
    #                       "subnets": [
    #                         "<redacted-ip>/8",
    #                         "<redacted-ip>/16"
    #                       ]
    #                     }
    #     res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, subnet_data)
    #     self.step.genInfo(res)
    #     time.sleep(5)

    def startOverlayManager(self):
        self.step.genStep("Start overlay manager service.")
        overlay_manager = {
            "tunnelMode": "ipsec",
            "ipsecUdpPortIncrement": 10,
            "ipsecPresharedKey": None,
            "pollingInterval": 60,
            "overlayPaused": False,
            "ipsecUdpGlobalPort": 12000,
            "enableIpslaRuleOrchestration": True,
            "overwriteExistingTunnels": True,
            "autoReclassifyValues": 60,
            "enable": True,
            "resetAllFlows": False,
            "settings": {}
        }
        for i in range(1, 4):
            overlay_manager["settings"][str(i)] = {
                                  "admin": "up",
                                  "retryCount": 30,
                                  "dscp": "be",
                                  "autoMaxBandwidth": True,
                                  "mode": "ipsec_udp",
                                  "udpDestinationPort": 4163,
                                  "udpFlows": 256,
                                  "ipsecAntiReplayWindow": "1024",
                                  "authenticationAlgorithm": "sha1",
                                  "encryptionAlgorithm": ""
                              }
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager)
        self.step.genInfo(res)

    def configureHA(self):
        ha_data = getGmsRestSession(GmsRestURL.HAGROUPS)
        self.startOverlayManager()
        if len(ha_data) == 0:
            self.step.genStep("Pls run setup test case to configure HA")
            assert_true(False)
        else:
            self.step.genStep("HA already configured.")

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
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                                     "backup": [wan_labels[self.drive_data['wan_labels'][1]]], "crossConnect": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]]}}}
                                                             #"backup": [wan_labels[self.drive_data['wan_labels'][0]]]}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.ol_id)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3, loops=60, interval=15)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3, loops=60, interval=15)
        self.step.genStep("Verify 6 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6, loops=60, interval=15)

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def interfaceConfig(self, sp, interface, state=True):
        self.step.genStep("{0} {1} interface on {2} apppliance".format(state, interface, sp['name']))
        interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        int_data = copy.deepcopy(interface_data)
        for index, info in enumerate(int_data['ifInfo']):
            if info['ifname'] == interface:
                int_data['admin'] = state
                interface_data['ifInfo'][index]['admin'] = state
        appliancePostBySp(RestURL.NETWORK_INTERFACES, interface_data, sp)

    def restoreVRRPPriority(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "vrrp" in x and "priority" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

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
        time.sleep(60)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2), self.old_app2_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        self.step.genInfo("HA group deleted")

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def getNetworkInterfaces(self, nepk):
        """
        Get Network Interfaces
        """
        network_interfaces = {}
        results = getGmsRestSession(GmsRestURL.APPLIANCE_NETWORK_INTERFACES % nepk)
        for key in results['ifInfo']:
            network_interfaces[key['ifname']] = key['ipv4']
        return network_interfaces

    def configVRRPByRest(self, sps=[], exp_cfg={}):
        for sp, name in enumerate(sps):
            vrrp_data = []
            if exp_cfg != {}:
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
                        "groupId": exp_vrrp['group_id']
                    }
                    vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.nepks[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def getVRRPByRest(self, nepk):
        if self.vrrp_rest_type == 'gms':
            get_vrrp = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % nepk)
        else:
            get_vrrp = applianceGetBySp(RestURL.VRRP, self.sps[sp])
        self.step.genInfo(get_vrrp)
        return get_vrrp

    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.restoreConfigureTG()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

