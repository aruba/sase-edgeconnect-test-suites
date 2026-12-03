from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaOverlayCustomBondingEdgehaTemp(SystemVxoaVRFTemp, FlowsHelpers, object):
    """
    Steps of this template:
    1. Create ACL policy in SPA and SPB
    2. Add a new overlay under custom bonding policy and apply it to appliances.
    3. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    4. Send matched traffic from tga to tgc.
    5. Show interface bonded tunnel status
    6. Verify related configuration updated
    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions_all = [ApplianceSession(x) for x in self.sps]
        self.spsession = [self.spsessions_all[0], self.spsessions_all[1],self.spsessions_all[2]]
        self.spsessions = [self.spsessions_all[0], self.spsessions_all[1],self.spsessions_all[2]]
        self.tgs = createSpecificTgInfos(['autofeat3-tga', 'autofeat3-tgc'], 'full')
        self.tga = self.tgs[0]  # Traffic Client A
        self.tgc = self.tgs[1]  # Traffic Server B
        self.step.genStep("login to wanem")
        self.wanem_session = createWanemCliSession()
        self.spa_wan0 = self.tb_para["SP1_APPIP"]
        self.spa_wan1 = self.tb_para["SP1_WAN1_IP"]
        self.spc_wan0 = self.tb_para["SP3_APPIP"]
        self.spc_wan1 = self.tb_para["SP3_WAN1_IP"]

        self.ha_localIP = self.drive_data['ha_localIP'][0]
        self.ha_peerIP = self.drive_data['ha_peerIP'][0]
        self.haSyncInterface = self.drive_data['haSyncInterface'][0]
        self.ha_subnet = self.drive_data['ha_subnet'][0]
        self.ha_mask = self.drive_data['ha_mask'][0]
        self.ha_vlanStart = self.drive_data['ha_vlanStart'][0]
        self.regions = self.drive_data['regions']
        self.wanem_int = self.drive_data['wanem_int']


        self.gmsrest = GmsRest()

        self.ha_link = 'lan1'
        self.HA_appliances = self.drive_data['HA_appliances']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.nepks = [a_ne, b_ne, c_ne]

        self.fCli = FlowsCli()

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.wan_labels = self.gmsrest.getWANLabels()

        # first link
        self.delay_jitter_loss = "0 0 0"
        #second link
        self.delay_jitter_loss_2 = "0 0 0"

        self.overlay_name = "test_custombp"
        self.acl_name = "AnyTraffic"
        self.tunnel_overlay = "to_%s_%s" % (self.sps[2]['name'], self.overlay_name)
        self.tunnel_mpls1 = "to_%s_MPLS1-MPLS1" % self.sps[2]['name']
        self.tunnel_mpls2 = "to_%s_MPLS2-MPLS2" % self.sps[2]['name']
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps[2]['name']

        self.bonding_policy = 'cb'
        self.brownoutConfig = {'loss': 5, 'latency': 50, 'jitter': 0}
        self.useBackupOnBrownout = False
        self.useSecondaryOnBrownout = False
        self.pathLoading = 3
        self.minFecPercentage = 2
        self.maxFecPercentage = 20
        self.disqualifyBehavior = 1
        self.linkReorderFrequency = 2
        self.minPOCWait = 0
        self.maxPOCWait = 100
        self.fecWaitTime = 80
        self.wanLabelMap = {}
        self.tunnel_type = "ipsec"

        self.expect_bonding_policy = {'ha': 'high-availability', 'hq': 'high-quality', 'ht': 'high-throughput', 'he': 'high-efficiency', 'cb': 'custom'}
        self.expect_bonding_policy_tunbug = {'ha': 'High Availability', 'hq': 'High Quality', 'ht': 'High Throughput', 'he': 'High Efficiency', 'cb': 'Custom'}
        #self.expect_load_balance_policy = {3: 'waterfall-by-quality', 2: 'load-balance-by-local-link-utilization', 1: "load-balance-by-local-link-capability"}
        self.expect_load_balance_policy = {3: 'waterfall-by-quality', 2: 'load-balance-by-local-link-utilization', 1: "load-balance-by-local-link-capacity"}
        self.expect_disqualify_behavior = {1: "on-overlay-brownout", 2: "on-underlay-brownout"}
        self.expect_disqualify_behavior_tunbug = {1: "disqualify on overlay brownout", 2: "disqualify on underlay brownout"}

        self.expect_link_reorder_frequency = {2: "moderate"}
        self.expect_link_reorder_frequency_tunbug = {2: "Moderate"}
        self.port = 2481
        self.ol_ids = []
        self.max_overlays = 7

        self.vrrp_vip_address = self.drive_data['vrrp_vip_address'][0]
        self.vrrp_rest_type = 'gms'
        self.vrrp_priority = int(self.drive_data['vrrp_priority'][0])
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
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
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }


        self.init()

    def configureDelayJitterLossOnWanem(self):
        self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem1." % self.delay_jitter_loss)
        # delay jitter loss
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
        # if need config delay,jitter, or loss in wanem2
        if self.delay_jitter_loss_2 != "0 0 0":
            self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem2." % self.delay_jitter_loss_2)
            cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")
        self.step.genStep("Wait for 60s.")
        time.sleep(60)

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgc.")
        self.tgc['tgsess'].execute('nohup iperf -s -p %s &' % self.port)
        # self.tga['tgsess'].execute('nohup iperf -c  %s -t 800 -b 10.000000M -l 8K -p %s &' % (self.tgc['datapath_ip'],
        #                                                                                       self.port))
        self.tga['tgsess'].execute('nohup iperf -c  %s -u -t 1200 -b 10.000000M -p %s &' % (self.tgc['datapath_ip'],
                                                                                              self.port))
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))

    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf")
        self.tgc['tgsess'].execute("killall iperf")

    def verifyFlowEmpty(self):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))

    def configACLPolicy(self):
        self.__deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, self.sps[i]['name']))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)
        time.sleep(3)

    def __deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep('Delete ACL policy on appliance %s' % self.sps[i]['name'])
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def getBondedTunnelID(self):
        ret = self.spsessions[0].execute("show tunnel %s" % self.tunnel_overlay)
        self.bondedTunnelID = re.findall(r'ID:\s+(\S+)', ret)[0]

    def getUnderlayTunnelIDsByName(self):
        self.link_id[self.tunnel_mpls] = self.getTunnelID(self.tunnel_mpls)
        self.link_id[self.tunnel_internet] = self.getTunnelID(self.tunnel_internet)

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def configTunnelType(self):
        self.step.genStep("Configure tunnel type: %s" % self.tunnel_type)
        if self.tunnel_type == "ipsec":
            self.step.genInfo("Default tunnel type")
        else:
            self.step.genInfo("change tunnel type")

        # configure tunnel with different type: ipsec, ipsec udp, gre, udp
        #overlay manager

    def changeLabels(self):
        pass

    def configLabels(self):
        self.step.genStep('Configure Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]])
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]])
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]])
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]])

    def restore(self):
        self.step.genStep('Restore Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]], False)
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]], False)

    def configLabelsOnSP(self, sess, interface, label, configured=True):
        #rtr3 - wan0, rtr4 - wan1
        if interface == "wan0":
            inter_id = "rtr2"
            if sess == self.spsessions[0]:
                ip = self.spa_wan0
            else:
                ip = self.spc_wan0

        else:
            inter_id = "rtr3"
            if sess == self.spsessions[0]:
                ip = self.spa_wan1
            else:
                ip = self.spc_wan1
        conf = "" if configured else "no"
        sess.execute("%s system router %s ip %s label %s" % (conf, inter_id, ip, label))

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
                    deleteGmsRestSession(GmsRestURL.REGION_DELETE % str(data['regionId']))

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def unassignRegions(self):
        sp_region = []
        self.step.genStep("Unassign regions to appliances.")
        for nepk in [self.nepks[0], self.nepks[1], self.nepks[2]]:
            sp_region.append({"nePk":nepk,"regionId":"0"})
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
        for nepk in [self.nepks[0], self.nepks[1], self.nepks[2]]:
            #sp_region[nepk] = region_id[0]
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignDifferentRegions(self):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in [self.nepks[0], self.nepks[1], self.nepks[2]]:
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        for nepk in [self.nepks[2]]:
            if sp_region[2]['nePk'] == nepk :
                sp_region[2]['regionId']= region_id[1]
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def configHub(self, nepks = []):
        self.step.genStep("Configure HA appliances as Hub")
        for nepk in nepks:
            json_data={
              "id": "%s" % nepk,
              "networkRole": 1,
              "site": "",
              "sitePriority": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)

    def unconfigHub(self, nepks = []):
        self.step.genStep("Configure HA appliances as Hub")
        for nepk in nepks:
            json_data = {
                "id": "%s" % nepk,
                "networkRole": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)

    def configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def configOverlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (self.bonding_policy, self.wan_ports))
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4', "cb": '5'}

        ol = {'name': self.overlay_name,
              "topology": {
                  "topologyType": 2,
                  "hubs": ["%s" % self.nepks[0], "%s" % self.nepks[1]],
                  "useRegions": True,
                  "externalHubs": []
              },
              "match": {"acl": self.acl_name},
              'bondingPolicy': bp[self.bonding_policy],
              "brownoutThresholds": {"loss": self.brownoutConfig['loss'],
                                     "latency": self.brownoutConfig['latency'],
                                     "jitter": self.brownoutConfig['jitter']},
              'wanPorts': self.wan_ports,
              'useBackupOnBrownout': self.useBackupOnBrownout,
              'useSecondaryOnBrownout': self.useSecondaryOnBrownout,
              'pathLoading': self.pathLoading,
              'minFecPercentage': self.minFecPercentage,
              'maxFecPercentage': self.maxFecPercentage,
              'disqualifyBehavior': self.disqualifyBehavior,
              'linkReorderFrequency': self.linkReorderFrequency,
              'minPOCWait': self.minPOCWait,
              'maxPOCWait': self.maxPOCWait,
              'fecWaitTime': self.fecWaitTime,
              'wanLabelMap': {}
              }
        self.ol_id = self.gmsrest.addOverlay(ol)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['autofeat3-ecva', 'autofeat3-ecvb','autofeat3-ecvc']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        time.sleep(90)

    def configMaxOverlays(self):
        self.step.genStep("Add max no of overlay and apply: bonding policy %s, wan ports: %s." % (self.bonding_policy, self.wan_ports))
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4', "cb": '5'}
        for overlays in range(self.max_overlays):
            ol = {'name': self.overlay_name+str(overlays),
                  "topology": {
                      "topologyType": 2,
                      "hubs": ["%s" % self.nepks[0], "%s" % self.nepks[1]],
                      "useRegions": True,
                      "externalHubs": []
                  },
                  "match": {"acl": self.acl_name},
                  'bondingPolicy': bp[self.bonding_policy],
                  "brownoutThresholds": {"loss": self.brownoutConfig['loss'],
                                         "latency": self.brownoutConfig['latency'],
                                         "jitter": self.brownoutConfig['jitter']},
                  'wanPorts': self.wan_ports,
                  'useBackupOnBrownout': self.useBackupOnBrownout,
                  'useSecondaryOnBrownout': self.useSecondaryOnBrownout,
                  'pathLoading': self.pathLoading,
                  'minFecPercentage': self.minFecPercentage,
                  'maxFecPercentage': self.maxFecPercentage,
                  'disqualifyBehavior': self.disqualifyBehavior,
                  'linkReorderFrequency': self.linkReorderFrequency,
                  'minPOCWait': self.minPOCWait,
                  'maxPOCWait': self.maxPOCWait,
                  'fecWaitTime': self.fecWaitTime,
                  'wanLabelMap': {}
                  }
            self.ol_id = self.gmsrest.addOverlay(ol)
            self.ol_ids.append(self.ol_id)
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['autofeat3-ecva', 'autofeat3-ecvb', 'autofeat3-ecvc']]]
            self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        time.sleep(90)

    def updateOverlay(self, data):
        self.step.genStep("Update and apply overlay.")
        self.gmsrest.updateOverlay(self.ol_id, data)
        time.sleep(90)

    # def checkBondingPolicy(self, overlay=self.overlay_name, expected_bonding_policy=self.bonding_policy):
    def checkBondingPolicy(self, overlay='', expected_bonding_policy=''):
        self.step.genStep("Check the Bonding policy correctly configured")
        ret = ''
        ret = self.spsessions[0].execute("show overlay %s" % overlay)
        actual_bonding_policy = re.findall(r'Bonding policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected bonding policy: %s, actual bonding policy: %s" % (
        self.expect_bonding_policy[expected_bonding_policy], actual_bonding_policy))
        assert_equal(self.expect_bonding_policy[expected_bonding_policy], actual_bonding_policy)


    def changeOverlayFromCLI(self):
        self.step.genStep("Configure Overlay from CLI")
        self.spsessions[0].execute("overlay %s bonding-policy %s" % (self.overlay_name, self.bonding_policy))
        self.spsessions[0].execute("overlay %s disqualify-behavior %s" % (self.overlay_name, self.disqualifyBehavior))
        self.spsessions[0].execute("overlay %s load-balance-policy %s" % (self.overlay_name, self.pathLoading))
        self.spsessions[0].execute("overlay %s reorder-speed %s " % (self.overlay_name, self.linkReorderFrequency))
        self.spsessions[0].execute("overlay %s fec-wait-time %s " % (self.overlay_name, self.fecWaitTime))
        self.spsessions[0].execute("overlay %s brownout-thres %s " % (self.overlay_name, self.brownoutConfig))
        self.spsessions[0].execute("overlay %s max-fec-percentage %s " % (self.overlay_name, self.maxFecPercentage))
        self.spsessions[0].execute("overlay %s min-fec-percentage %s " % (self.overlay_name, self.minFecPercentage))
        self.spsessions[0].execute("overlay %s poc-wait-time-max %s " % (self.overlay_name, self.maxPOCWait))
        self.spsessions[0].execute("overlay %s poc-wait-time-min %s " % (self.overlay_name, self.minPOCWait))
        #self.spsessions[0].execute("overlay %s internet-traffic  %s " % (self.overlay_name, self.minPOCWait))
        #self.spsessions[0].execute("overlay %s wan-label INET1 boundary-behavior on-brownout %s " % (self.overlay_name, self.label))
        #self.spsessions[0].execute("overlay %s topology %s " % (self.overlay_name, self.minPOCWait))
        #self.spsessions[0].execute("overlay %s overlay-priority %s " % (self.overlay_name, self.overlay_priority))
        #self.spsessions[0].execute("overlay %s zone %s " % (self.overlay_name, self.fecWaitTime))

    def verifyOverlayConfigurationFromCLI(self):
        self.step.genStep("Verify overlay configuration from CLI")
        ret = self.spsessions[0].execute("show overlay")
        actual_bonding_policy = re.findall(r'Bonding policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected bonding policy: %s, actual bonding policy: %s" % (
        self.expect_bonding_policy[self.bonding_policy], actual_bonding_policy))
        assert_equal(self.expect_bonding_policy[self.bonding_policy], actual_bonding_policy)

        # Load balance policy
        actual_load_balance_policy = re.findall(r'Load balance policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected load balance policy: %s, actual load balance policy: %s" % (
            self.expect_load_balance_policy[self.pathLoading], actual_load_balance_policy))
        assert_equal(self.expect_load_balance_policy[self.pathLoading], actual_load_balance_policy)

        # Disqualify behavior
        actual_disqualify_behavior = re.findall(r'Disqualify behavior:\s+(\S+)', ret)[0]
        self.step.genInfo(
            "expected disqualify behavior: %s, actual disqualify behavior: %s" % (self.expect_disqualify_behavior[self.disqualifyBehavior], actual_disqualify_behavior))
        assert_equal(self.expect_disqualify_behavior[self.disqualifyBehavior], actual_disqualify_behavior)

        # Minimum Fec percentage
        actual_min_fec = re.findall(r'Minimum Fec percentage :\s+(\S+)', ret)[0]
        self.step.genInfo("expected minimum Fec percentage: %s, actual minimum Fec percentage: %s" % (self.minFecPercentage, int(float(actual_min_fec))))
        assert_equal(self.minFecPercentage, int(float(actual_min_fec)))

        # Maximum Fec percentage
        actual_max_fec = re.findall(r'Maximum Fec percentage :\s+(\S+)', ret)[0]
        self.step.genInfo(
            "expected maximum Fec percentage: %s, actual maximum Fec percentage: %s" % (
                self.maxFecPercentage, int(float(actual_max_fec))))
        assert_equal(self.maxFecPercentage, int(float(actual_max_fec)))

        # FEC wait time
        actual_fec_wait_time = re.findall(r'FEC wait time :\s+(\S+)ms', ret)[0]
        self.step.genInfo(
            "expected FEC wait time: %s, actual FEC wait time: %s" % (
                self.fecWaitTime, int(actual_fec_wait_time)))
        assert_equal(self.fecWaitTime, int(actual_fec_wait_time))

        # Min/Max POC wait time
        poc = re.findall(r'Min/Max POC wait time :\s+(\S+)ms', ret)[0].split("ms/")
        actual_min_poc = int(poc[0])
        actual_max_poc = int(poc[1])
        self.step.genInfo(
            "expected Min POC wait time: %s, actual Min POC wait time: %s" % (
                self.minPOCWait, actual_min_poc))
        assert_equal(self.minPOCWait, actual_min_poc)

        self.step.genInfo(
            "expected Max POC wait time: %s, actual Max POC wait time: %s" % (
                self.maxPOCWait, actual_max_poc))
        assert_equal(self.maxPOCWait, actual_max_poc)

        # Reorder speed
        actual_reorder_speed = re.findall(r'Reorder speed:\s+(\S+)', ret)[0]
        self.step.genInfo(
            "expected reorder speed: %s, actual reorder speed: %s" % (
                self.expect_link_reorder_frequency[self.linkReorderFrequency], actual_reorder_speed))
        assert_equal(self.expect_link_reorder_frequency[self.linkReorderFrequency], actual_reorder_speed)

    def verifyOverlayConfigurationFromTunbug(self):
        self.step.genStep("Verify overlay configuration from tunbug")
        ret = self.spsessions[0].execute("tunbug noo")
        actual_bonding_policy = re.findall(r'Bonding policy:\s+(.*)\r', ret)[0]
        self.step.genInfo("expected bonding policy: %s, actual bonding policy: %s" % (
            self.expect_bonding_policy_tunbug[self.bonding_policy], actual_bonding_policy))
        assert_equal(actual_bonding_policy, self.expect_bonding_policy_tunbug[self.bonding_policy])

        # Load balance policy
        actual_load_balance_policy = re.findall(r'Load balance policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected load balance policy: %s, actual load balance policy: %s" % (
            self.expect_load_balance_policy[self.pathLoading], actual_load_balance_policy))
        assert_equal(self.expect_load_balance_policy[self.pathLoading], actual_load_balance_policy)

        # Disqualify behavior
        actual_disqualify_behavior = re.findall(r'Child tunnel disqualify behavior:\s+(.*)\r', ret)[0]
        self.step.genInfo(
            "expected disqualify behavior: %s, actual disqualify behavior: %s" % (
            self.expect_disqualify_behavior_tunbug[self.disqualifyBehavior], actual_disqualify_behavior))
        assert_equal(self.expect_disqualify_behavior_tunbug[self.disqualifyBehavior], actual_disqualify_behavior)

        # Minimum Fec percentage
        #Path Conditioning(FEC) percentage: min: 100.00%, max:100.00%
        actual_min_fec = re.findall(r'min:\s+(\S+)%', ret)[0]
        self.step.genInfo("expected minimum Fec percentage: %s, actual minimum Fec percentage: %s" % (self.minFecPercentage, int(float(actual_min_fec))))
        assert_equal(self.minFecPercentage, int(float(actual_min_fec)))

        # Maximum Fec percentage
        actual_max_fec = re.findall(r'max:(\S+)%', ret)[0]
        self.step.genInfo("expected maximum Fec percentage: %s, actual maximum Fec percentage: %s" % (self.maxFecPercentage, int(float(actual_max_fec))))
        assert_equal(self.maxFecPercentage, int(float(actual_max_fec)))

        wait_time = re.findall(r'max POC\):\s+(\S+)ms', ret)[0].split("ms/")
        actual_fec_wait_time = int(wait_time[0])
        actual_min_poc = int(wait_time[1])
        actual_max_poc = int(wait_time[2])

        # FEC wait time
        self.step.genInfo("expected FEC wait time: %s, actual FEC wait time: %s" % (self.fecWaitTime, int(actual_fec_wait_time)))
        assert_equal(self.fecWaitTime, int(actual_fec_wait_time))

        # Min/Max POC wait time
        self.step.genInfo("expected Min POC wait time: %s, actual Min POC wait time: %s" % (self.minPOCWait, actual_min_poc))
        assert_equal(self.minPOCWait, actual_min_poc)

        self.step.genInfo("expected Max POC wait time: %s, actual Max POC wait time: %s" % (self.maxPOCWait, actual_max_poc))
        assert_equal(self.maxPOCWait, actual_max_poc)

        # Reorder speed
        actual_reorder_speed = re.findall(r'Child tunnel reorder speed:\s+(\S+)', ret)[0]
        self.step.genInfo(
            "expected reorder speed: %s, actual reorder speed: %s" % (self.expect_link_reorder_frequency_tunbug[self.linkReorderFrequency], actual_reorder_speed))
        assert_equal(self.expect_link_reorder_frequency_tunbug[self.linkReorderFrequency], actual_reorder_speed)

    def verifyFlowsCount(self, expected, src_ip, dst_ip, loops=10, interval=10, ports=['0']):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        :param expected:
        :param src_ip:
        :param dst_ip:
        :param loops:
        :param interval:
        :param ports:
        :return:
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i+1, self.flows["Flows"]))
            if len(self.flows["Flows"]) >= expected:
                return True
            time.sleep(interval)
        return False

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
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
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

    def verifyBondedTunnelDetails(self):
        flag = False
        for i in range(10):
            ret = self.spsessions[0].execute("show tunnel %s" % self.tunnel_overlay)
            if self.verifyTunnelBlackBrownGreenList(ret) and self.verifyTunnelCurrentIDsList(ret) and \
                    self.verifyBondedTunnelStateBrown(ret):
                flag = True
                break
            else:
                time.sleep(5)
        assert_true(flag)

    def verifyTunnelBlackBrownGreenList(self, ret):
        self.step.genStep('Verify Tunnel Black Brown Green List and Current list')
        black_brown_green = []

        black = re.findall(r'Tunnel black list\s+(\S+)', ret)[0]
        brown = re.findall(r'Tunnel brown list\s+(\S+)', ret)[0]
        green = re.findall(r'Tunnel green list\s+(\S+)', ret)[0]
        current_list = re.findall(r'Tunnel current list\s+(\S+)', ret)[0]

        black_brown_green.append(black)
        black_brown_green.append(brown)
        black_brown_green.append(green)
        black_brown_green.append(current_list)

        if len(self.tunnel_black_brown_green_current_list) == 1:
            self.step.genInfo(
                "Tunnel black list: expected: %s , actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][0], black))
            self.step.genInfo(
                "Tunnel brown list: expected: %s, actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][1], brown))
            self.step.genInfo(
                "Tunnel green list: expected: %s, actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][2], green))
            self.step.genInfo(
                "Tunnel current list: expected: %s , actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][3], current_list))
            if black_brown_green != self.tunnel_black_brown_green_current_list[0]:
                return False

        else:
            self.step.genInfo(
                "Tunnel black list: expected: %s or %s, actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][0], self.tunnel_black_brown_green_current_list[1][0], black))
            self.step.genInfo(
                "Tunnel brown list: expected: %s or %s, actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][1], self.tunnel_black_brown_green_current_list[1][1], brown))
            self.step.genInfo(
                "Tunnel green list: expected: %s or %s, actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][2], self.tunnel_black_brown_green_current_list[1][2], green))
            self.step.genInfo(
                "Tunnel current list: expected: %s or %s , actual: %s" % (
                self.tunnel_black_brown_green_current_list[0][3], self.tunnel_black_brown_green_current_list[1][3], current_list))
            if black_brown_green != self.tunnel_black_brown_green_current_list[0] and \
                    black_brown_green != self.tunnel_black_brown_green_current_list[1]:
                return False

        if black_brown_green[1] != '0x0':
            assert_true(self.verifyTunnelBrownReason(ret, black_brown_green[1]))

        return True

    def verifyTunnelBrownReason(self, ret, brown_link):
        self.step.genStep('Verify Tunnel Brown Reason')
        expected_delay = int(self.delay_jitter_loss.split()[0])
        expected_jitter = int(self.delay_jitter_loss.split()[1])
        expected_loss = int(self.delay_jitter_loss.split()[2])

        brown_reason_loss = re.findall(r'Brown reason loss\s+(\S+)', ret)[0]
        brown_reason_latency = re.findall(r'Brown reason latency\s+(\S+)', ret)[0]
        brown_reason_jitter = re.findall(r'Brown reason jitter\s+(\S+)', ret)[0]

        # only delay
        if bool(expected_delay) and not bool(expected_jitter) and not bool(expected_loss):
            self.step.genInfo('brown reason latency: expected: %s , actual: %s' % (brown_link, brown_reason_latency))
            if brown_reason_loss != '0x0' or brown_reason_latency != brown_link or brown_reason_jitter != '0x0':
                return False

        # jitter with delay
        elif bool(expected_jitter) and bool(expected_delay) and not bool(expected_loss):
            self.step.genInfo('brown reason jitter: expected: %s , actual: %s' % (brown_link, brown_reason_jitter))
            if brown_reason_loss != '0x0' or brown_reason_latency != '0x0' or brown_reason_jitter != brown_link:
                return False

        # loss, jitter with delay
        elif bool(expected_loss) and bool(expected_delay) and bool(expected_jitter):
            self.step.genInfo('brown reason loss: expected: %s , actual: %s' % (brown_link, brown_reason_loss))
            self.step.genInfo('brown reason latency: expected: %s , actual: %s' % (brown_link, brown_reason_latency))
            if brown_reason_loss != brown_link or brown_reason_latency != brown_link or brown_reason_jitter != '0x0':
                return False

        # only loss
        else:
            self.step.genInfo('brown reason loss: expected: %s , actual: %s' % (brown_link, brown_reason_loss))
            if brown_reason_loss != brown_link or brown_reason_latency != '0x0' or brown_reason_jitter != '0x0':
                return False

        return True

    def verifyTunnelCurrentIDsList(self, ret):
        self.step.genStep('Verify Tunnel curr ids list')
        self.getUnderlayTunnelIDsByName()
        self.cur_ids_list = []
        if self.tunnel_black_brown_green_current_list[0][3] == '0x3':
            cur_ids_1 = re.findall(r"Tunnel curr ids list  \(\s(.*)\s\)", ret)[0].split()[0]  # 252
            cur_ids_2 = re.findall(r"Tunnel curr ids list  \(\s(.*)\s\)", ret)[0].split()[1]  # 253
            self.cur_ids_list.append(cur_ids_1)
            self.cur_ids_list.append(cur_ids_2)
            if sorted(self.cur_ids_list) != sorted(self.link_id.values()):
                return False
            self.step.genInfo('Current id list: expected: %s , actual: %s' % (list(self.link_id.values()), self.cur_ids_list))

        else:
            cur_ids = re.findall(r"Tunnel curr ids list  \(\s(.*)\s\)", ret)[0]  # 253
            self.cur_ids_list.append(cur_ids)
            if cur_ids not in list(self.link_id.values()):
                return False
            self.step.genInfo('Current id list: %s in %s' % (self.cur_ids_list, list(self.link_id.values())))

        return True

    def verifyBondedTunnelStateBrown(self, ret):
        self.step.genStep('Verify Bonded Tunnel State Brown')
        bonded_brown = re.findall(r'Bonded tunnel state brown\s(\S+)', ret)[0]
        bonded_brown_latency = re.findall(r'Bonded tunnel state brown Latency\s(\S+)', ret)[0]
        bonded_brown_loss = re.findall(r'Bonded tunnel state brown Loss\s(\S+)', ret)[0]
        bonded_brown_jitter = re.findall(r'Bonded tunnel state brown Jitter\s(\S+)', ret)[0]

        self.step.genInfo('Bonded tunnel state brown: expected: %s, actual: %s' %
                          (self.bonded_state_brown_latency_loss_jitter[0], bonded_brown))
        if self.bonded_state_brown_latency_loss_jitter[0] != bonded_brown:
            return False

        self.step.genInfo('Bonded tunnel state brown Latency: expected: %s, actual: %s' %
                          (self.bonded_state_brown_latency_loss_jitter[1], bonded_brown_latency))
        if self.bonded_state_brown_latency_loss_jitter[1] != bonded_brown_latency:
            return False

        self.step.genInfo('Bonded tunnel state brown Loss: expected: %s, actual: %s' %
                          (self.bonded_state_brown_latency_loss_jitter[2], bonded_brown_loss))
        if self.bonded_state_brown_latency_loss_jitter[2] != bonded_brown_loss:
            return False

        self.step.genInfo('Bonded tunnel state brown Jitter: expected: %s, actual: %s' %
                          (self.bonded_state_brown_latency_loss_jitter[3], bonded_brown_jitter))
        if self.bonded_state_brown_latency_loss_jitter[3] != bonded_brown_jitter:
            return False

        return True

    def verifySelectedBondedTunnel(self, spsession='', tunnel='', expected_tunnel=''):
        ret = ''
        ret = spsession.execute("show tunnel %s" % tunnel)
        info = re.findall('.*\(*\)\(\$\)', ret)
        self.step.genInfo("Bonded Tunnel selection for Traffic is: %s, Expected tunnel is:%s" % (info,expected_tunnel))
        assert_true(expected_tunnel in info[0],"Bonded Tunnel selection for Traffic check")

    def systemVxoaOverlayCustomBondingEdgehaTemp(self):
        self.before()
        self.configTunnelType()
        self.configACLPolicy()
        self.configLabels()
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfigurationFromCLI()
        self.verifyOverlayConfigurationFromTunbug()
        self.sendIperfTraffic()
        #self.verifyFlowsCount()
        self.after()

    def systemVxoaOverlayCustomBondingEdgehaNoTrafficTemp(self):
        '''
        steps:
         1. set ha data to initial
         2. create overlay with these parameters
         3. verify cli
         4. change parameters with cli
         5. verify again
        '''
        self.configACLPolicy()
        self.configLabels()
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.changeOverlayFromCLI()
        self.verifyOverlayConfiguration()

    def systemVxoaOverlayCustomBondingEdgehaConfigurationTemp(self):
        self.configACLPolicy()
        # self.configLabels()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()
        self.configHub(nepks = [self.nepks[0], self.nepks[1]])
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.sendIperfTraffic()

    def systemVxoaOverlayCustomBondingEdgehaSpokeConfigurationTemp(self):
        self.configACLPolicy()
        # self.configLabels()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()
        self.configHub(nepks = [self.nepks[2]])
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.sendIperfTraffic()

    def systemVxoaOverlayCustomBondingEdgehaRegionsConfigurationTemp(self):
        self.configACLPolicy()
        # self.configLabels()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignDifferentRegions()
        self.configHub(nepks = [self.nepks[0],self.nepks[1],self.nepks[2]])
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.sendIperfTraffic()

    def systemVxoaMaxOverlayCustomBondingEdgehaConfigurationTemp(self):
        self.configACLPolicy()
        # self.configLabels()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()
        self.configHub(nepks = [self.nepks[0], self.nepks[1]])
        self.configMaxOverlays()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.sendIperfTraffic()

    def systemVxoaOverlayCustomBondingEdgehaSetup(self):
        self.step.genStep('Configure HA')
        json_data = '''{
                          "0": {
                            "appliances": [
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              },
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              }
                            ],
                            "subnet": "%s",
                            "mask": %s,
                            "vlanStart": %s
                                }
                        }''' % (self.nepks[0], self.ha_link, self.haSyncInterface, self.ha_localIP,
                                    self.ha_peerIP, self.nepks[1], self.ha_link, self.haSyncInterface,
                                    self.ha_peerIP, self.ha_localIP, self.ha_subnet, self.ha_mask, self.ha_vlanStart)
        json_data = json.loads(json_data)
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], HAdetail=json_data)
        self.step.genStep('Configure VRRP priority')
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)
        time.sleep(120)
        self.enableSubnetSharing()

    def enableSubnetSharing(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond901 = compareApplianceVersion(self.spsession[0], "9.0.1")
        if self.beyond901:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def systemVxoaOverlayCustomBondingEdgehaTeardown(self):
        self.step.genStep('UnConfigure HA')
        self.step.genStep("Deleting HA group")
        HAdetail = {
        }
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)
        self.step.genInfo("HA group deleted")
        self.step.genInfo("Deleting VRRP ")
        self.configVRRPByRest(sps=self.HA_appliances)
        time.sleep(60)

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

    def verifyOverlayConfiguration(self):
        self.verifyOverlayConfigurationFromCLI()
        self.verifyOverlayConfigurationFromTunbug()

    def verifyOverlayConfigurationAgain(self):
        pass

    def changeOverlayConfiguration(self):
        pass

    def before(self):
        pass

    def after(self):
        pass

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.__abortSendTrafficsByIperf()
            # self.restore()
            # self.restoreLabels()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.unconfigHub(nepks = [self.nepks[0], self.nepks[1], self.nepks[2]])
            self.unassignRegions()
            self.removeRegions()
            self.wanem_session.execute("ifconfig %s up" % self.wanem_int[0])
            self.wanem_session.execute("ifconfig %s up" % self.wanem_int[1])
            self.createDelayLoss(interfaces=[self.wanem_int[0], self.wanem_int[1]], enable_delay=True, delay="0",
                                 enable_loss=True, loss="0", using_kwanem=True)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

