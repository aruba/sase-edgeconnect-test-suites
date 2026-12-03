import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemHAVXOAOverlayTemp(FlowsHelpers, unittest.TestCase):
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
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['OFFSHORE2-VXA', 'OFFSHORE2-VXC', 'OFFSHORE2-VXB']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.fCli = FlowsCli()
        self.bonding_policy = 1
        self.tg_names = ['offshore2-tga', 'offshore2-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()
        self.ol_name = "yotan_HA"
        self.step.genStep("Remove old overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.vxoa55835 = 0
        self.ha_link = 'wan1'
        time.sleep(10)
        self.init()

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
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_0858') + "/24 metric 30"))

        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")
        self.spsessions[1].execute(("subnet " + lab_credentials.get('ip_0858') + "/24 metric 50"))

    def systemHAVXOAOverlayTemp(self):
        self.configureHA()
        self.configureInternalSubnet()
        time.sleep(10)

        self.addSubnet()
        self.createOverlay()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.before()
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

        self.configureTG()
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.send_PT_Traffic()
        self.verifyPTFlow()
        self.after()

    def flapHALink(self,ha_link):

        self.step.genStep("Flapping HA Link %s" %ha_link)
        self.spsessions[0].execute("interface %s shutdown" %ha_link)
        self.spsessions[0].execute("no interface %s shutdown" %ha_link)
        self.step.genStep("Sleeping for 40 Sec")
        time.sleep(40)

    def waitForallPTTunnelsup(self, spsession):
        for i in range(200):
            output = spsession.execute("show tunnel Passthrough_Internet_%s" % self.ol_name)
            if "Up - Active" in output:
                self.step.genInfo("Currently Internet PT Tunnel is up")
                return
            else:
                time.sleep(5)
                self.step.genInfo("Waiting %d seconds, Currently Internet PT Tunnel is disabled...." % (i+1) * 5)
                if i % 20 == 0:
                    wanemsession = createWanemCliSession(1)
                    wanemsession.execute("service network restart", timeout=60)
                    wanemsession.execute("service iptables restart", timeout=60)
        assert_false(True, "Wait 100 loops PT tunnel is not enable.")

    def verifyFlow(self):

        tunnel_name = ["to_%s_%s" % (self.sp_names[2], self.ol_name), "to_%s_MPLS-MPLS" % self.sp_names[2],
                       "to_%s_Internet-Internet" % self.sp_names[2]]
        found = False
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
        self.step.genInfo("Configure ip route on tga.")
        output = self.tgs[0]['tgsess'].execute("ip route")
        lines = output.splitlines()
        for line in lines:
            if line.startswith("default"):
                self.tgs[0]['tgsess'].execute("ip route del %s" % line)

        self.step.genInfo(("Run ip route add default via " + lab_credentials.get('ip_0859') + " dev eth1"))
        self.tgs[0]['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0543') + " dev eth0"))
        self.tgs[0]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0859') + " dev eth1"))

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
                            if details['NAT']['WAN SNAT']['NAT type'] == "source-nat" and details['NAT']['WAN SNAT']['NAT IP'] == (lab_credentials.get('ip_0871')):
                                found = True
                                break
                        else:
                            time.sleep(2)
                    else:
                        if "NAT" in details and "NAT" in details['NAT'] and 'NAT type' in details['NAT']['NAT']:
                            if details['NAT']['NAT']['NAT type']=="source-nat" and details['NAT']['NAT']['NAT flow state']=="Forward NAT" and details['NAT']['NAT']['NAT IP']==(lab_credentials.get('ip_0871')):
                                found = True
                                break
                        elif "NAT Info" in details and "NAT" in details['NAT Info'] and 'NAT type' in details['NAT Info']['NAT']:
                            if details['NAT Info']['NAT']['NAT type'] == "source-nat" and details['NAT Info']['NAT']['NAT flow state']=="Forward NAT" and details['NAT Info']['NAT']['NAT IP']==(lab_credentials.get('ip_0871')):
                                found = True
                                break
                        elif "NAT Info (Passthrough)" in details and "NAT (Passthrough)" in details['NAT Info (Passthrough)'] and 'NAT type' in details['NAT Info (Passthrough)']['NAT (Passthrough)']:
                            if details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type']=="source-nat" and details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state']=="Forward NAT" and details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT IP']==(lab_credentials.get('ip_0871')):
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
        self.spsessions[2].execute("active-flows reset-all")

        client_tg['tgsess'].execute("nohup ping %s  -f -s 1400 &" % self.tb_para['TG1_DPIP'])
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


    def configureInternalSubnet(self):
        self.step.genStep("Configure internal subnets")
        subnet_data = {
                          "subnets": [
                            (lab_credentials.get('ip_0449') + "/8"),
                            (lab_credentials.get('ip_3021') + "/16")
                          ]
                        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, subnet_data)
        self.step.genInfo(res)
        time.sleep(5)

    def startOverlayManager(self):
        self.step.genStep("Start overlay manager service.")
        overlay_manager = {
            "tunnelMode": "ipsec",
            "ipsecUdpPortIncrement": 1000,
            "ipsecPresharedKey": None,
            "pollingInterval": 300,
            "overlayPaused": False,
            "ipsecUdpGlobalPort": 12020,
            "enableIpslaRuleOrchestration": True,
            "overwriteExistingTunnels": True,
            "autoReclassifyValues": 60,
            "enable": True,
            "resetAllFlows": False,
            "settings": {}
        }
        for i in range(1,4):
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
            self.step.genStep('Configure HA')
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
            c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
            postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % a_ne, {"overlaySettings": {"ipsecUdpPort": "12030"}})
            postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % c_ne, {"overlaySettings": {"ipsecUdpPort": "12040"}})
            a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
            c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
            a_deployment['sysConfig']['haIf'] = 'wan1'
            c_deployment['sysConfig']['haIf'] = 'wan1'
            a_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
                {"ip": self.tb_para['vxa1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxc1-lan1-ip'], "dhcp": False,
                 "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
                 "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
            a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
                {"ip": self.tb_para['vxa1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
                 "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
                 "vlan": 101}], "side": "lan"})
            c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
                {"ip": self.tb_para['vxc1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxa1-lan1-ip'], "dhcp": False,
                 "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
                 "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
            c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
                {"ip": self.tb_para['vxc1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
                 "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
                 "vlan": 100}], "side": "lan"})
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
            postGmsRestSession(GmsRestURL.HAGROUPS, {"0": {"appliances": [{"nePk": a_ne, "haIf": "wan1"}, {"nePk": c_ne, "haIf": "wan1"}],"subnet": self.tb_para['ha_subnet']}})

            time.sleep(20)
            self.step.genInfo("Modify label on deployment for HA deployment")

            self.spsessions[0].execute("no cli session paging enable")
            output = self.spsessions[0].execute("show running-config")
            interface = [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
            self.spsessions[0].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
            self.spsessions[1].execute("no cli session paging enable")
            output = self.spsessions[1].execute("show running-config")
            interface = [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
            self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)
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
                                           "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]],
                                                             "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3, loops=60, interval=15)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3, loops=60, interval=15)
        self.step.genStep("Verify 6 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6, loops=60, interval=15)

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def restoreVRRPPriority(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "vrrp" in x and "priority" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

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
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

