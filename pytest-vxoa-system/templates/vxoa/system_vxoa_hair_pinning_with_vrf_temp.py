from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaHairPinningWithVrfTemp(object):

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # flows
        self.flowscli = FlowsCli()
        # VXs
        self.sp_name = ['autovrfhp-ecva', 'autovrfhp-ecvb', 'autovrfhp-ecvc', 'autovrfhp-ecvd']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['autovrfhp-tga1', 'autovrfhp-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']
        # vxa wan0
        self.spb_wan0 = self.tb_para['ecvb-wan0-ip']
        # vxa lan0
        self.spb_lan0 = self.tb_para['ecvb-lan0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['ecvc-wan0-ip']
        # vxa lan1
        self.spc_lan1 = self.tb_para['ecvc-lan1-ip']
        # vxa lan2
        self.spc_lan2 = self.tb_para['ecvc-lan2-ip']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c', self.spa_wan0, self.spc_wan0, 0],
            ['b2c', self.spb_wan0, self.spc_wan0, 1],
            ['c2a', self.spc_wan0, self.spa_wan0, 2],
            ['c2b', self.spc_wan0, self.spb_wan0, 2]
        ]
        self.bonding_policy = 1
        self.overlay_name = "hairpin_vrf"
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.gmsrest = GmsRest()
        #
        self.spoke_ip = self.sps[0]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.spoke_ip:
                self.spoke_nepk = app['nePk']
        logger.info(self.spoke_nepk)

        logger.info(self.sps[1])
        self.spoke2_ip = self.sps[1]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.spoke2_ip:
                self.spoke2_nepk = app['nePk']
        logger.info(self.spoke2_nepk)

        logger.info(self.sps[2])
        self.hub_ip = self.sps[2]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.hub_ip:
                self.hub_nepk = app['nePk']
        logger.info(self.hub_nepk)

        logger.info(self.sps[3])
        self.hub2_ip = self.sps[3]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.hub2_ip:
                self.hub2_nepk = app['nePk']
        logger.info(self.hub2_nepk)
        self.bio_detail = {
            "name": "hairpin_vrf",
            "topology": {
              "topologyType": 2,
              "hubs": ["%s" % self.hub_nepk],
              "useRegions": True,
              "externalHubs": []
            },
            "match": {
              "overlayAcl": "{\"data\":{\"Overlay_hairpin_vrf\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            },
            "brownoutThresholds": {
              "loss": 0,
              "latency": 0,
              "jitter": 0
            },
            "wanPorts": {
              "primary": [
                "1",
                "2"
              ],
              "secondary": [],
              "backup": [],
              "multiCrossConnect": {}
            },
            "bondingPolicy": 2,
            "useBackupOnBrownout": False,
            "pathLoading": 3,
            "minFecPercentage": 2,
            "maxFecPercentage": 20,
            "disqualifyBehavior": 1,
            "linkReorderFrequency": 2,
            "minPOCWait": 0,
            "maxPOCWait": 100,
            "fecWaitTime": 80,
            "useSecondaryOnBrownout": False,
            "wanLabelMap": {
              "1": {
                "priority": 0,
                "cost": 0,
                "boundaryBehavior": 1
              },
              "2": {
                "priority": 0,
                "cost": 0,
                "boundaryBehavior": 1
              }
            },
            "trafficClass": "1",
            "tunnelUsagePolicy": {
              "1": {
                "condition": 1,
                "links": [
                  "1-1",
                  "2-2"
                ]
              },
              "2": {
                "condition": 2,
                "links": [
                  "1-1",
                  "2-2"
                ]
              }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
              "policyList": [
                "local_breakout",
                "backhaul_via_overlay"
              ],
              "localBreakout": {
                "primary": [
                    "2"
                ],
                "backup": []
              },
              "pathLoad": 1,
              "serviceLevelObjective": 1,
              "brownoutLossThreshold": 0,
              "brownoutLatencyThreshold": 0,
              "brownoutJitterThreshold": 0,
              "bandwidthThreshold": 80,
              "excludeBrownoutLinks": False
            },
            "zoneId": 0
        }
        self.all_segments = self.drive_data['all_segments']
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']
        #
        self.regions = self.drive_data['regions']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.all_segments = self.drive_data['all_segments']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.default_list = ["Default", "Default"]
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.lan0_subiface_ip = self.drive_data['lan0_subiface_ip']
        self.lan0_vlan = self.drive_data['lan0_vlan']
        self.lan0_sub_int_nw = self.drive_data['lan0_sub_int_nw']
        self.eth1_subiface_ip = self.drive_data['eth1_subiface_ip']
        self.appA_lan_ifaces = self.drive_data['appA_lan_interfaces']
        self.appB_lan_ifaces = self.drive_data['appB_lan_interfaces']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.regions = self.drive_data['regions']
        self.fw_zones = self.drive_data['fw_zones']
        self.internet_gatewayip = self.drive_data['internet_gatewayip']
        self.internet_dnsip = self.drive_data['internet_dnsip']
        self.appA_params = {
            "appliance":self.sps[0],
           # "lan0":[
            self.appA_lan_ifaces[0]:[
                {
                "vrf":self.default_list[0],
                "zone": self.default_list[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_subiface_ip[0],   # spa lan0 sub ifcae ip
                "vlan": self.lan0_vlan[0]
            }]
        }
        self.appB_params = {
            "appliance": self.sps[1],
            # "lan0":[
            self.appB_lan_ifaces[0]: [
                {
                    "vrf": self.default_list[0],
                    "zone": self.default_list[0],
                    "label": self.all_lan_labels[0],
                    "ip": self.lan0_subiface_ip[1],  ## spb lan0 sub ifcae ip
                    "vlan": self.lan0_vlan[0]
                }]
        }
        #####
        self.init()
        self.sys_mode = [getSystemMode(x) for x in self.spsessions]

        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def removeExistRoutePolicies(self):
        self.step.genStep('Remove original route policies')
        for sp, sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)

    def configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(20)
        # Create new ones
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active

        for num,sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def confgiHairPin(self, sess, status='enable'):
        self.step.genStep("%s Hair-pin option" % status)
        sess.execute("system int-hairpin %s" % status)
        output=sess.execute("show system")
        for line in output.splitlines():
            if (re.search(r"Internal hairpin Enabled", line)):
                m=re.findall("Internal hairpin Enabled:\\t\\t([a-z]+)", line)
                if (m[0] == "yes"):
                    logger.info("Internal Hairpin is Enabled on Hub")
                else:
                    logger.info("Internal Hairpin is disabled on Hub")

    def setHubAppliance(self, sp):
        # remove subnects 0.0.0.0/0 from all the other sps
        self.step.genStep("Remove subnects 0.0.0.0/0 from all the other sps")
        for num, sess in enumerate(self.spsessions):
            sess.execute('no subnet 0.0.0.0/0')
        if sp >= 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep("set %s as hub and advertising 0.0.0.0/0" % self.sp_name[sp])
            if self.beyond821:
                self.spsessions[sp].execute('subnet 0.0.0.0/0')
            else:
                self.spsessions[sp].execute('subnet 0.0.0.0/0 advertize enable')

    def verifyExternalHairpin(self, sp):
        applianceCliToShell(self.spsessions[sp])
        cmd = "tcpdump -i lan0 host %s and host %s -c 4" % (self.dp_ip[0], self.dp_ip[1])
        logs = self.spsessions[sp].execute(cmd)
        time.sleep(15)
        self.spsessions[sp].execute("killall tcpdump")
        self.step.genInfo(logs)
        assert_true(self.dp_ip[0] in logs)
        assert_true(self.dp_ip[1] in logs)
        applianceShellToCli(self.spsessions[sp])

    def enableRegionalRouting(self, enable=True):
        self.step.genStep("%s Regional Routing on GMS." % ('Enable' if enable else 'Disable'))
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_manager_settings['enableInterRegionRouting'] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager_settings)

    def removeRegions(self):
        self.step.genStep("Remove regions: %s." % self.regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGIONS_NAME + "/?regionId=" + str(data['regionId']))

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp, outbound_tunnel):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]) and outbound_tunnel == str(x[29])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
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
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def configOverlay(self, data=""):
        self.createBIO_vrf(BIOdetail=self.bio_detail)
        self.applyBIO(BIO=self.bio_detail['name'])
        self.step.genStep("Verify overlay(count:3)/underlay(count:6) tunnels are applied on hub by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

    def unassignRegions(self):
        sp_region = []
        self.step.genStep("Unassign regions to appliances.")
        for nepk in [self.spoke_nepk, self.spoke2_nepk, self.hub_nepk, self.hub2_nepk]:
            sp_region.append({"nePk": nepk, "regionId": 0})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignRegions(self):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in [self.spoke_nepk, self.spoke2_nepk, self.hub_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        for nepk in [self.hub2_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[1]})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def sendAndVerifyFlow(self,svrf="Default", dvrf="Default"):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # test icmp
        self.step.genStep('Send traffic with ping')
        pinging(self.tgs[0], self.tgs[1])
        self.__waitAndVerifyFlows(2, 0, svrf, dvrf)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test tcpperf
        self.step.genStep('Send traffic with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1])
        self.__waitAndVerifyFlows(2, 1, svrf, dvrf)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2])
        self.__waitAndVerifyFlows(2, 2, svrf, dvrf)
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, svrf="Default", dvrf="Default", wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.tgs[0]['datapath_ip'],
                                             dst_ip=self.tgs[1]['datapath_ip']
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in self.exp_tn)
        assert_true(self.flowscli.flows['Flows'][0]['SVRF'] in svrf, "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][0]['DVRF'] in dvrf, "Destination vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['tunnel'] in self.exp_tn)
        assert_true(self.flowscli.flows['Flows'][1]['SVRF'] in svrf, "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['DVRF'] in dvrf, "Destination vrf is correct")
        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0], self.sps[sp], self.exp_tn[0])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[0]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN2"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0],
                                             self.sps[sp], self.exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[1]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN1"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

    def flowReset(self):
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[3].execute('active-flows reset-all')

    def addStaticRoutesOnSp(self, sp, segment="Default", prefixes=[], nexthop="0.0.0.0", interface="default", metric=50, dir="ANY", comment=''):
        self.step.genStep("Adding routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if not rest_data:
            rest_data['prefix'] = {}
        for prefix in prefixes:
            data = {
                    "self": prefix,
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            rest_data['prefix'][prefix] = data
        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)

    def removeStaticRoutesOnSp(self, sp, segment="Default", prefixes=[]):
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if rest_data:
            self.step.genStep("Removing the routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
            for prefix in prefixes:
                rest_data['prefix'].pop(prefix, None)
            appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)
        else:
            self.step.genInfo('No routes present')

    def systemVxoaHairPinningWithVrfTemp(self):
        pass

    def tearDown(self):
        pass
