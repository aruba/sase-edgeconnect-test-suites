import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *

class SystemVxoaFWZHubsTemp(FlowsHelpers):
    """
    1. Configure hubs
    2. Configure overlay and apply
    3. Configure related routes, zones
    4. Send traffic and verify it is disallowed
    5. Configure security policy to allow
    6. Send traffic and verify it is allowed.
    author: ytan
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga1', 'tgb1', 'tgc1'], params_match_rule = 'full')

        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.hostname_spa = re.findall(r'Hostname: (\S*)', self.spsessions[0].execute("show hosts"))[0]
        self.hostname_spb = re.findall(r'Hostname: (\S*)', self.spsessions[1].execute("show hosts"))[0]
        self.hostname_spc = re.findall(r'Hostname: (\S*)', self.spsessions[2].execute("show hosts"))[0]

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond8210 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0368')))
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.enableSubnetSharingAndAddLocal()
        self.gmsrest = GmsRest()
        self.tg_client = None
        self.tg_server = None
        self.dest_ip = ""
        self.ips = []
        self.sps_flow = None
        self.tx_tunnel = ""
        self.rx_tunnel = ""
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping" #ping/tcp
        self.init()

    def addServiceName(self):
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {"service_1": {"name": self.service_name}})

    def delServiceName(self):
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {})

    def addOverlays(self):

        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.overlay_name, "topology": {"topologyType": 2, "hubs": [self.b_ne], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1", "2"], "backup": []},
                        "bondingPolicy": "1",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}},
                        "hubInternetPolicies": {self.b_ne: {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"],"backup": []}}}
                        }
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(overlay_data)

    def restoreSec(self, sps=None):
        sec_data = {
              "data": {
                "map1": {
                }
              },
              "options": {
                "merge": False,
                "templateApply": False
              }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps = sps)

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b', 'c']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def sendTraffic(self):
        if self.traffic_type == "ping":
            self.step.genInfo("Start send ping traffic")
            self.tg_client["tgsess"].execute("killall ping")
            time.sleep(2)
            self.tg_client["tgsess"].execute("nohup ping %s &" % self.dest_ip)
        else:
            self.step.genInfo("Start send tcp traffic")
            self.tg_server["tgsess"].execute("killall iperf")
            self.tg_client["tgsess"].execute("killall iperf")
            time.sleep(2)
            self.tg_server["tgsess"].execute("nohup iperf -p 6000 -s &")
            self.tg_client["tgsess"].execute("nohup iperf -c %s -p 6000 -t 200 &" % self.dest_ip)


    def systemFWZHubsTemp(self):
        self.step.genStep("Configure to disallow flow with Security Policy")
        self.before()
        self.step.genStep("Send traffic with %s" % self.traffic_type)
        self.sendTraffic()
        self.step.genStep("Verify flow is disallowed and Security is expected")
        self.verifyTraffic()
        self.step.genStep("Configure to allow flow with Security Policy")
        self.after()
        self.step.genStep("Resend traffic with %s" % self.traffic_type)
        self.sendTraffic()
        time.sleep(10)
        self.step.genStep("Verify flow is allowed and Security is expected")
        self.verifyTraffic()
        self.step.genStep("Verify other related information")
        self.verifyOthers()

    def verifyOthers(self):
        pass

    def createIpsecTunnelCLI(self, spsession, tunnel_name="", s_ip="", d_ip="", key="", peer_name=""):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(5)
                pass
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel %s ipsec ike-version 1" % tunnel_name)
        spsession.execute("interface tunnel %s peer-name %s" % (tunnel_name, peer_name))
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(2)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], sps=None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        for flow in flows:
            details = {}
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sps)
            for info in raw_info:
                for tab in list(info.keys()):
                    if tab != "General":
                        continue
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            flows_get.append(details)
        return flows_get

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')
        for sp in self.sps:
            self._add_Lan_WAN_label(interface="wan0",sp=sp,lable="MPLS",type="wan")
            self._add_Lan_WAN_label(interface="wan1", sp=sp, lable="Internet", type="wan")


    def createTunnels(self, spsessions, ip_pairs, mode):
        self.tunnel_names = []
        self.step.genStep("Use CLI to create tunnels using the interfaces.")
        int_pairs = ip_pairs
        for i, sess in enumerate(spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            names = []
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip.replace(".", "_"), remote_ip.replace(".", "_"))
                names.append(tunnel_name)
                if mode == "ipsec" or mode == "gre":
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_name, local_ip, remote_ip))
                else:
                    sess.execute(
                        "interface tunnel %s create %s %s 32 auto %s" % (tunnel_name, local_ip, remote_ip, mode))
                if mode == "ipsec":
                    sess.execute("interface tunnel %s ipsec preshared-key ecorg" % tunnel_name)
                    sess.execute("interface tunnel %s ipsec enable" % (tunnel_name))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            self.tunnel_names.append(names)

        for i, sess in enumerate(spsessions):
            for j in range(20):
                output = sess.execute("show tunnel %s" % self.tunnel_names[i][0])
                if "Up - " in output:
                    break
                else:
                    time.sleep(5)

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def reboot(self, index=0):
        self.spsessions[index].execute("wr m")
        self.spsessions[index].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[index]])
        self.step.genStep("Wait 50 seconds to reboot spa")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[index].close()
        self.spsessions[index] = ApplianceSession(self.sps[index])

    def addFirewallZoneByRest(self, zones = {"1":{"name":"LAN_Zone"}}):
        # {"1":{"name":"aaa"}}
        postGmsRestSession(GmsRestURL.ZONES, zones)

    def configureInternalSubnets(self, subnets=[]):
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnets)

    def applyOverlays(self, num_tunnels=6):
        """
        Apply overlays to appliances
        """
        #self.restoreLabels()
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gmsrest.getOverlays()
        for ol,nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i,ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gmsrest.addApplyOverlays(nepk=nepk, overlayid=id)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=num_tunnels, loops=60, interval=15)

    def configureSecurityPolicies(self, secmaps = {}, sps = None):
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sps)
        time.sleep(120)

    def updateZoneForDeployment(self, sps = None, interface_name=[], zone_value=0):
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)

        for interface in deployment['modeIfs']:
            if interface["ifName"] in interface_name:
                interface["applianceIPs"][0]["zone"] = zone_value

        ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
        self.step.genInfo("Post API return value: %s" % ret)

    def configureSec(self, sps=None, data_list = ["1_0", "0_1"]):
        sec_data = {
            "data": {
                "map1": {
                }
            },
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        for item in data_list:
            sec_data["data"]["map1"][item] = {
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
                    },
                    "65535": {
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
                            "action": "deny"
                        }
                    }
                }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps=sps)

    def updateZoneForDeploymentVLAN(self, sps = None, interface_name="", zone_value=0):
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)

        for interface in deployment['modeIfs']:
            if interface_name.startswith("%s." % interface["ifName"]):
                for ip in interface["applianceIPs"]:
                    if "vlan" in list(ip.keys()) and ip["vlan"] == int(interface_name.split(".")[1]):
                        ip["zone"] = zone_value

        ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
        self.step.genInfo("Post API return value: %s" % ret)

    def tearDown_Case(self):
        pass

    def verifyTraffic(self):
        find = False
        for i in range(10):
            flow_data = None
            if self.traffic_type == "ping":
                flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=self.ips, sps=self.sps_flow)
            else:
                flow_data = self.getFlowDetailRestByIPsTCP(ips=self.ips, sps=self.sps_flow)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)
                    if self.tx_tunnel == "None" or self.tx_tunnel == "":
                        route_data["Tx Action"] = self.tx_tunnel
                    if "Rx Action" in list(route_data.keys()) and self.rx_tunnel in route_data["Rx Action"] and "Tx Action" in list(route_data.keys()) and \
                            self.tx_tunnel in route_data["Tx Action"] and self.wan_routing in route_data["WAN routing"] and self.lan_routing in route_data["LAN routing"]:
                        if len(self.sec) > 0:
                            sec_data = json_data['General']['Security']
                            self.step.genInfo(sec_data)
                            find = True
                            for sec_key in list(self.sec.keys()):
                                if sec_key in list(sec_data.keys()) and self.sec[sec_key] not in sec_data[sec_key]:
                                    find = False
                                    break
                            if find:
                                break
                        else:
                            find = True

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def getFlowDetailRestByIPsTCP(self, ips=[], sps=None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        if not flows:
            flows = [x for x in applianceGetBySp(RestURL.ENDED_FLOWS % "5m", sps)['flows'] if sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        for flow in flows:
            details = {}
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sps)
            for info in raw_info:
                for tab in list(info.keys()):
                    if tab != "General":
                        continue
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            flows_get.append(details)
        return flows_get

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_ip="", vlan_id=10, next_hop="", sps=None):
        subInterface_data = {
          "ip": vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": next_hop if interface_name.startswith("wan") else "",
          "wanSide": False if interface_name.startswith("lan") else True,
          "lanSide": False if interface_name.startswith("wan") else True,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {}
        }
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(subInterface_data)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sps)
        self.step.genInfo(ret)

    def verifyInternalSubnetsOnAppliance(self):
        for i in range(10):
            output = self.spsessions[1].execute("show running-config").splitlines()
            for line in output:
                if "internal-subnets" in line and (lab_credentials.get('ip_0449') + "/8") not in line:
                    return True
            time.sleep(10)
        return False


    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            if len(self.tgs_info) > 0:
                for tgs in self.tgs_info:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs_info)
            for i in range(3):
                json_data = {}
                try:
                    appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[i])
                except Exception as e:
                    pass
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)