import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVXOADynamicShaperBandwidthTemp(SystemVxoaVRFTemp, FlowsHelpers, unittest.TestCase):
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
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[2]['datapath_ip']
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[3]['datapath_ip']
        self.init()  # Testcase specific init will override this

        self.sp_names = ['autovrf-ecva', 'autovrf-ecvb', 'autovrf-ecvc']
        # self.sps = []
        # for name in self.sp_names:
        #     sp_conf = ApMgmGlobals.getApplianceByIndex(name)
        #     self.sps.append(sp_conf)
        self.sps.pop()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.allspsessions.pop()
        self.spsessions = self.allspsessions
        self.fCli = FlowsCli()
        self.bonding_policy = 1
        #self.tg_names = ['autovrf-tga', 'autovrf-tgc1']
        self.tgs = [self.tgs[1], self.tgs[3]]
        self.step.genStep("login to wanem")
        self.wansession = createWanemCliSession()
        self.step.genInfo("Completed Initial setup")
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()
        self.ol_name = "yotan_HA"
        self.gmsrest.renameInterfaceLabels(["MPLS1", "INET1", "LTE", "Voice", "Data", "MPLS2", "INET2"])
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond9000 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0386')))
        self.vxoa55835 = 0
        self.ha_link = 'lan1'

        self.HA_appliances = self.drive_data['HA_appliances']
        self.skip_errors = False
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.nepks = [a_ne, b_ne, c_ne]
        self.MPLS1_tunnel = "to_%s_MPLS1-MPLS1"
        self.INET1_tunnel = "to_%s_INET1-INET1"
        self.Passthrough_INET1 = "Passthrough_INET1_%s"
        self.wanem_mpls = "eth2"
        self.nated_ip = self.drive_data['ecva-nated-ip'][0]
        self.ecva_wan0 = self.drive_data['ecva-wan0'][0]
        self.ecva_lan0_subnet = self.drive_data['ecva-lan0-subnet'][0]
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
        self.in_shaper = self.drive_data['in_shaper'][0]
        self.out_shaper = self.drive_data['out_shaper'][0]
        self.template = self.drive_data['template'][0]
        self.int_bw = self.drive_data['int_bw'][0]
        self.wanem_int = self.drive_data['wanem_int']
        self.ha_localIP = self.drive_data['ha_localIP'][0]
        self.ha_peerIP = self.drive_data['ha_peerIP'][0]
        self.haSyncInterface = self.drive_data['haSyncInterface'][0]
        self.ha_subnet = self.drive_data['ha_subnet'][0]
        self.ha_mask = self.drive_data['ha_mask'][0]
        self.ha_vlanStart = self.drive_data['ha_vlanStart'][0]
        self.in_shaper = int(self.in_shaper)
        self.out_shaper = int(self.out_shaper)
        self.int_bw = int(self.int_bw)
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

    def SystemVXOADynamicShaperBandwidthTemp(self):
        self.configureHA()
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

    def checkHAStatus(self, spsession):
        self.step.genInfo("Check the HA Status")
        if not compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0440'))):
            applianceCliToShell(spsession)
            output = spsession.execute("tunbug E0")
            for line in output.splitlines():
                if (re.search(r"State ", line)):
                    match = re.findall("State ([a-z]+|[A-Z]+)", line)
            assert_true("CONNECTED" in match[0], "HA Status connected")
            applianceShellToCli(spsession)
        else:
            command_output = spsession.execute("show cluster")
            # Define a regex pattern to match the Peer IP and State
            pattern = re.compile(r'(?P<peer_ip>\d+\.\d+\.\d+\.\d+)\s+(?P<state>\w+)')

            # Search for matches in the command output
            matches = pattern.finditer(command_output)

            # Process the matches
            for match in matches:
                peer_ip = match.group('peer_ip')
                state = match.group('state')
            assert_true("OK" in state, "Cluster Peer IP Status OK check")


    def checkShaper(self, spsession, conf_rate='', dyn_rate='', direction="outbound"):
        self.step.genInfo("Check the %s shaper configured" % (direction))
        output = spsession.execute("show shaper")
        rate=[]
        for line in output.splitlines():
            if (re.search(r"Max Rate\(cfg\/dyn\) : ", line)):
                match= re.findall("Max Rate\(cfg\/dyn\) : ([0-9]+) \/ ([0-9]+) kbps", line)
                rate.append(match)
        if (direction=="inbound"):
            self.step.genInfo("Actual Inbound Configured rate:%s , Expected Inbound Configured rate: %s" % (int(rate[1][0][0]),conf_rate))
            assert_equal(int(rate[1][0][0]), conf_rate,"Inbound Configured rate is correct")
            self.step.genInfo("Actual Inbound Dynamic rate:%s Expected Inbound Dynamic rate: %s" % (int(rate[1][0][1]), dyn_rate))
            assert_equal(int(rate[1][0][1]), dyn_rate, "Inbound Dynamic rate Configured is correct")
        else:
            self.step.genInfo("Actual Outbound Configured rate:%s , Expected Outbound Configured rate: %s" % (int(rate[0][0][0]), conf_rate))
            assert_equal(int(rate[0][0][0]), conf_rate,"Outbound Configured rate is correct")
            self.step.genInfo("Actual Outbound Dynamic rate:%s Expected Outbound Dynamic rate: %s" % (int(rate[0][0][1]), dyn_rate))
            assert_equal(int(rate[0][0][1]), dyn_rate, "Outbound Dynamic rate Configured is correct")
    def waitForallPTTunnelsup(self, spsession):
        for i in range(200):
            output = spsession.execute("show tunnel Passthrough_INET1_%s" % self.ol_name)
            if "Up - Active" in output:
                self.step.genInfo("Currently Internet PT Tunnel is up")
                return
            else:
                time.sleep(5)
                self.step.genInfo("Waiting %d seconds, Currently Internet PT Tunnel is disabled...." % (i+1) * 5)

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
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]], wan_labels[self.drive_data['wan_labels'][3]]],
                                     "backup": [], "crossConnect": []},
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

        self.step.genStep("Verify 4 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=4, loops=60, interval=15)
        self.step.genStep("Verify 4 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=4, loops=60, interval=15)
        self.step.genStep("Verify 8 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=8, loops=60, interval=15)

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

    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

