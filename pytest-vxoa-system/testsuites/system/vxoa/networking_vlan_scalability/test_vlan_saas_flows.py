import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_saas_flows,
    pytest.mark.skip()
]
class TestVlanSaaSFlows(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49545: LAN clients connected on VLAN interfaces should be able to perform SaaS operation and appliances should optimize the flows
    author: ytan
    """
    def test_vlan_saas_flows(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 50 VLAN LAN interfaces and 50 VLAN WAN interfaces with unique "label" on ECVA and ECVB.')
        self.configNetworkWan1OnECVA(state="connect")
        self.configureSubInterfaceFromApplianceA(self.a_deployment, num=50, start=2, appliance_name="spa")
        self.configureSubInterfaceFromApplianceB(self.b_deployment, num=50, start=131, appliance_name="spb")

        self.spsessions[0].execute("no cli session paging enable")

        self.step.genInfo("Configure vlan on wanem")
        self.configureVLANOnTGWanEM(self.wanemsession, num=50, start=181, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=50, start=52, interface_name="eth1")
        self.step.genInfo("Configure vlan on tgb")
        self.configureVLANOnTGWanEM(self.tgs[1]["tgsess"], num=self.max_vlan-50, start=131, interface_name="eth1", target="tg")
        self.step.genInfo("Configure vlan on tga")
        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=self.max_vlan-50, start=2, interface_name="eth3", target="tg")

        self.step.genStep("2. Create 5 BIOs with 'Overlay/Appliance ACL' to match all the LAN interfaces traffic and respective WAN bonding policy to cover all the WAN labels (10 per BIOs).")
        self.configureRouteOnWanEM(self.wanemsession, num=50, start=52, interface="eth1")
        self.configureRouteOnWanEM(self.wanemsession, num=50, start=181, interface="eth2")

        self.ips = [random.randint(0,11),random.randint(12, 21),random.randint(22, 31),random.randint(32, 41),random.randint(42, 49)]
        self.acl_name = "acl_yotan"
        self.ol_name = "ol_yotan"

        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [56 + x for x in self.ips], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": True, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": ["2"]}}}
        self.createOverlay(overlay_data)

        self.step.genStep("Verify 6 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=6, loops=50, interval=20)
        self.step.genStep("3. From traffic generators initiate traffic matching the VLAN Interface IPs and the Overlay/Underlays from ECVA to ECVB.")

        self.setUpOptimizingSaaSServices()
        self.configOptMap()
        self.configRoute()
        self.configInternetTrafficSNAT()
        self.configureSaasCert(state=True)

        self.tgs[1]['tgsess'].execute(('ip route add default via ' + lab_credentials.get('ip_1420') + ' dev eth1'))
        self.tgs[1]['tgsess'].execute('openssl s_client -connect www.bing.com:443 -msg', timeout=2)

        self.step.genStep('Verify the SSL flows, the memory and CPU usage on the appliances')
        flow = False
        urls = self.getAvailableUrls()
        for url in urls:
            if self.verifySslTraffic(['Yes', 'Yes', 'Yes', 'Yes']):
                flow = True
                break
            else:
                self.step.genInfo("Terminate the openssl session on tgb and try again")
                output = self.tgs[1]['tgsess'].execute('\003')
                time.sleep(2)
                output = self.tgs[1]['tgsess'].execute('ps aux | grep openssl')
                self.step.genInfo(output)
                out_client = self.tgs[1]['tgsess'].execute('openssl s_client -connect %s:443 -msg' % url, timeout=5)
        assert_true(flow)

    def getOverlayTunnelName(self, spsession):
        ret = spsession.execute("show tunnel summary")
        lines = ret.splitlines()
        for line in lines:
            if line.startswith("bondedTunnel"):
                fields = line.split()
                return fields[0]

    def setUpOptimizingSaaSServices(self):
        self.step.genStep('Using CLI command to enable SaaS optimization on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas enable")
            sess.execute("write memory")
        time.sleep(6)

        for sp in range(2):
            for i in range(10):
                self.step.genStep('Loop [%s]----Get Cloud Application' % (i))
                allCloudRes = applianceGetBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, self.sps[sp])
                if allCloudRes != {} and 'application' in allCloudRes:
                    self.optionOffice365(allCloudRes, sp)
                    break
                else:
                    self.step.genInfo('Wait for 1 seconds')
                    time.sleep(1)

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        json_data = self.getFlowDetailRestByApplication(col=3, val='Office365', col2=27, val2=self.ol_name, col3=28, val3=self.ol_name, other_app="no")
        if json_data != {}:
            if "Optimization" in list(json_data['General'].keys()):
                json_data = json_data['General']['Optimization']
            if "Optimization" in list(json_data.keys()):
                json_data = json_data['Optimization']['Optimization']

            self.step.genInfo(json_data)
            if 'TCP Acceleration Configured' in list(json_data.keys()):
                self.step.genInfo('%s,%s,%s,%s' % (
                    json_data['TCP Acceleration Configured'], json_data['TCP Acceleration Status'],
                    json_data['SSL Acceleration Configured'], json_data['SSL Acceleration Status']))
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                    'TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    return True
        return False

    def getFlowDetailRestByApplication(self, col=17, val='2401', col2=27, val2='', col3=28, val3='', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and val2.lower() in str(x[col2]).lower() and val3.lower() in str(x[col3]).lower()]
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
            return  details

    def optionOffice365(self, allCloudRes, sp):
        self.step.genStep('Using Rest API to option Office365 in optimization table')
        countFlag = 0
        for appNum in allCloudRes['application']:
            if "Office365" in allCloudRes['application'][appNum]['app_name']:
                json_data = {"num_pings": allCloudRes['num_pings'],
                             "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                              "self": allCloudRes['application'][appNum]['self'],
                                              "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                              "enabled": True,
                                              "app_name": allCloudRes['application'][appNum]['app_name'], "ports": "",
                                              "client_enabled": True,
                                              "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                              "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                             "rtt_interval": allCloudRes['rtt_interval'],
                             "enable": True,
                             "user_modifed": allCloudRes['user_modifed']
                             }
                res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, self.sps[sp])
                assert_equal(res, "Successfully applied SaaS Optimization changes")
                countFlag = 1
        if countFlag == 0:
            assert_true(False, "Couldn't find Office365 in the optimization table")

    def configureSaasCert(self, state=False):
        self.step.genInfo('Post the ssl CA certs by appliance %s API.')
        for sp in range(2):
            json_data_ssl = {"config": {"signing": {}, "cert-substitution": state, "builtin_signing": True}}
            self.step.genInfo('Json data: %s' % json_data_ssl)
            resRes = appliancePostBySp(RestURL.SSLSUBSTITUTECERT, json_data_ssl, self.sps[sp])
            assert_equal(resRes['value'], "Set successful.")

    def configInternetTrafficSNAT(self):
        internet_tunnel = "Passthrough_Internet_%s" % self.ol_name
        self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop " + lab_credentials.get('ip_0509') + " dir from-wan"))
        self.spsessions[0].execute("interface tunnel %s nat-mode snat" % internet_tunnel)

    def unConfigInternetTrafficSNAT(self):
        internet_tunnel = "Passthrough_Internet_%s" % self.ol_name
        self.spsessions[0].execute(("no subnet 0.0.0.0/0 nexthop " + lab_credentials.get('ip_0509') + " dir from-wan"))
        self.spsessions[0].execute("no interface tunnel %s " % internet_tunnel)

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def configureRouteOnWanEM(self, session, num=50, start=131, interface="eth1"):
        for i in range(start, start + num):
            session.execute("ip route add 10.21.%d.0/24 via 10.21.%d.10 dev %s.%d" % (i, i, interface, i))

    def getAvailableUrls(self):
        for i in range(10):
            output_lines = self.spsessions[0].execute("tunbug hs").splitlines()
            url_lines = []
            for line in output_lines:
                if ":" in line or line.startswith("*") or "tunbug" in line or line == '':
                    continue
                elif "." in line:
                    url_lines.append(line)
            if len(url_lines) > 0:
                return url_lines

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        self.spsessions[1].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[1].execute("interface lan0 vrrp 10 priority 130")
        self.spsessions[2].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[2].execute("interface lan0 vrrp 10 priority 128")
        self.application_name = "Office365"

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
            set_labels["lan"][str(i)]={"name": "Data" + str(i-6), "active": True, "topology": 0 }
        for i in range(56, 106):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 56), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configVR(self, session, num=50, start=131):
        session.execute("configure terminal")
        for i in range(start, start + num):
            session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % i)
        session.execute("end")
        session.execute("write mem")

    def configureSubInterfaceFromApplianceA(self, json_data, num=50, start=131, appliance_name="spa"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == "lan2":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
                for i in range(start, start + self.max_vlan-50):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.20" % i
                    else:
                        vlan_next = ""
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i - start)],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan2":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start + num, start + num + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.1" % i
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": True,
                        "lanSide": False,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.wan_labels["MPLS" + str(i - start - num)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            else:
                mIf["applianceIPs"][0]["label"] = ""
        wan1_configuration = {
                              "devNum": "rtr5",
                              "ifName": "wan1",
                              "ifSide": "wan",
                              "applianceIPs": [
                                {
                                  "ip": (lab_credentials.get('ip_0510')),
                                  "mask": "24",
                                  "vlan": "",
                                  "subif": None,
                                  "wanNexthop": (lab_credentials.get('ip_0509')),
                                  "wanSide": True,
                                  "lanSide": False,
                                  "dhcp": False,
                                  "harden": 0,
                                  "behindNAT": "none",
                                  "label": "2",
                                  "maxBW": {
                                    "outbound": "4000"
                                  },
                                  "zone": 0,
                                  "comment": ""
                                }
                              ]
                            }
        json_data['modeIfs'].append(wan1_configuration)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute(
                'opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any' % self.application_name)
            sess.execute(
                'opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def configRoute(self):
        self.spsessions[0].execute('route-map map1 10 comment ""')
        self.spsessions[0].execute('route-map map1 10 match matchstr application:%s*' % self.application_name)
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.getOverlayTunnelName(self.spsessions[0]))

        self.spsessions[1].execute('route-map map1 10 comment ""')
        self.spsessions[1].execute('route-map map1 10 match matchstr application:%s*' % self.application_name)
        self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.getOverlayTunnelName(self.spsessions[1]))

    def configureSubInterfaceFromApplianceB(self, json_data, num=50, start=131, appliance_name="spa"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == "lan0":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
                for i in range(start, start+self.max_vlan-50):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
                        vlan_next = ""
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i - start)],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan0":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start + num, start + num + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": True,
                        "lanSide": False,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.wan_labels["MPLS" + str(i - start - num)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            else:
                mIf["applianceIPs"][0]["label"] = ""
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def tearDown_Case(self):
        self.configNetworkWan1OnECVA(state="disconnect")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        self.tgs[1]["tgsess"].execute("\003")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.tgs[1]["tgsess"], interface_name="eth1")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.configureSaasCert(state=False)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.unConfigInternetTrafficSNAT()
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas disable")
            sess.execute("write memory")
