import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper


class SystemVxoaBestInternetBreakTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1.
    2.
    3.
    Notice: Underlay should be active, basic assumption here is all links have underlay traffic, else no way we can measure
    author: zdai
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_name = ['tga', 'tgb']
        self.tgs_info = createSpecificTgInfos(self.tgs_name, 'full')
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.tga_eth1 = self.tb_para['tga-eth1']
        self.tgb_eth1 = self.tb_para['tgb-eth1']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1), createWanemCliSession(2)]
        self.gmsrest = GmsRest()
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.fCli = FlowsCli()
        # self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        #self.isBrownout = True
        self.port = '0'
        self.acl_name = "AnyTraffic"
        self.bonding_policy = 3
        self.overlay_name = "QA_bio"

        self.spa_test_version = None
        self.spb_test_version = None

        self.spa_current_version = self.getCurrentVersion(self.spsessions[0])
        self.spb_current_version = self.getCurrentVersion(self.spsessions[1])
        self.bestLink = ""

        # first link
        self.delay_jitter_loss = "0 0 0"
        self.delay_jitter_loss_2 = "0 0 0"
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.final_version = os.environ[
            'INTEROP_SPECIFIC_VERSION'] if "INTEROP_SPECIFIC_VERSION" in os.environ else ApMgmGlobals.getApVer()

        # appliance's tunnel setting not wanem
        self.jitterExp = 0
        self.latencyExp = 0
        self.lossExp = 0

        self.wanport_pri = [str(self.wan_labels[self.drive_data['wan_labels'][0]]),  # MPLS1
                            str(self.wan_labels[self.drive_data['wan_labels'][1]]),  # INET1
                            str(self.wan_labels[self.drive_data['wan_labels'][2]]),  # INET2
                            str(self.wan_labels[self.drive_data['wan_labels'][3]])]

        self.breakout_pri = [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                             str(self.wan_labels[self.drive_data['wan_labels'][2]]),
                             str(self.wan_labels[self.drive_data['wan_labels'][3]])]
        self.breakout_backup = []

        self.pathLoad = 1
        self.serviceLevelObjective = 5
        self.brownoutLossThreshold = 0
        self.brownoutLatencyThreshold = 0
        self.brownoutJitterThreshold = 0
        self.excludeBrownoutLinks = False
        # self.path_state = ['Active', 'Short Idle', 'Long Idle', "Down"]
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))

        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'], self.overlay_name)
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'], self.overlay_name)

        self.__enableSubnetSharingAndAddLocal()
        self.img_srv = self.drive_data['img_srv'][0]
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.img"
        #self.beyondTestVersion = compareApplianceVersion(self.spssession, self.test_version)
        self.orig_version_gms = GmsTestGlobals.getGMSVersion()
        assert_true(compareVersion(self.orig_version_gms, "8.10.0"))

        # tunbug not1
        self.expOl = None
        self.bw_crossed = None
        self.inet_fallthru_next_policy = None
        self.decisionCount = None
        self.bkupDisiCount = None
        self.inet_link_rank_based = None
        self.priList = None
        self.bkupList = None
        self.brown_loss = None
        self.brown_latency = None
        self.brown_jitter = None

        # Flow
        self.route_ol = None
        self.config_tx = None
        self.tx_action = None
        self.rx_action = None
        self.tx_reason = None
        self.lan_tx_action = None
        self.best_reason= None
        self.route_internet_flow = None
        self.route_wan_routing = None
        self.route_lan_routing = None

        # self.tunnel_init()
        self.ol_data = ""
        self.ol_data_hub = "hub"
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.max_tun = 5
        self.init()

    def getNexthopIp(self, spsess=1, interface="wan0"):
        #ip_route = self.spsessions[spsess].execute("show ip route")
        ip_route = self.spsessions[spsess].execute("show management route")
        if "Unrecognized" in ip_route:
            ip_route = self.spsessions[spsess].execute("show ip route")
        # self.step.genInfo(ip_route.splitlines())
        for tmp in ip_route.splitlines():
            if interface in tmp and "default" in tmp:
                tmp = ' '.join(tmp.split())
                # self.step.genInfo(tmp)
                nexthop = re.findall(r'/0 (.*) %s' % interface, tmp)[0]
                # self.step.genInfo(nexthop)
                return nexthop

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        cmds = ["system auto-subnet add-local-lan enable", "system auto-subnet add-local-wan enable"]
        for sess in self.spsessions:
            list(map(lambda x: sess.execute(x), cmds))

    def getCurrentVersion(self, session):
        """
        Get current appliance version.
        """
        response = session.execute("show version")
        #version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        version = re.search(r'(ECOS|VXOA) ([0-9\._]+)', response)
        assert_true(version)
        version = version.group(2)
        self.step.genInfo("Current version: %s." % version)
        return version

    def upgradeSP(self, session, test_version):
        self.step.genStep("Upgrade appliance version %s using CLI." % test_version)
        if '8.1.8' in test_version:
            self.image_url = "http://" + self.img_srv + "/builds/releases/%s/image-%s.zip"
            self.image = test_version
        else:
            self.image = appliancehelper.getLatestImageVersion(test_version)
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(session, self.image, image_url)

        self.step.genInfo("Wait for 10 seconds.")
        time.sleep(10)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(test_version in self.getCurrentVersion(session))

    def configureDelayJitterLossOnWanem(self):
        self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem1." % self.delay_jitter_loss)
        # delay jitter loss in wanem1
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
        # if need config delay,jitter, or loss in wanem2
        if self.delay_jitter_loss_2 != "0 0 0":
            self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem2." % self.delay_jitter_loss_2)
            cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")
        self.step.genStep("Wait for 30s.")
        time.sleep(30)

    def sendTraffic(self, dst_ip="", src_sess=""):
        if dst_ip == "":
            dst_ip = self.tga_eth1
        if src_sess == "":
            src_sess = self.tgb['tgsess']
        self.step.genStep("Send traffic to %s" % dst_ip)
        src_sess.execute('nohup ping %s &' % dst_ip)
        time.sleep(10)

    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def verifyFlowEmpty(self):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.tgb['datapath_ip'], ports=self.port))

    def configACLPolicy(self):
        self.__deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)
        time.sleep(3)

    def __deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def connectGms(self, spn):
        # self.step.genInfo("gms['mgmt_addr']:%s" % self.gms_host['mgmt_addr'])
        # Connect appliance with GMS
        gms_json = {
            self.gms_host['mgmt_addr']: {
                "self": self.gms_host['mgmt_addr'],
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        ret = appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, self.sps[spn])
        self.step.genInfo(ret)

    def getTunnelList(self, spsessions):
        tunnel_list = []
        for spsession in spsessions:
            response = spsession.execute("show tunnel summary").split('\r\n')
            for res in response[2:]:
                # Skip the separator line
                data = res.split()
                if data[1] != '-----':
                    tunnel_list.append(data[0])
        return tunnel_list

    def configOverlay(self, data=""):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        # self.delTunnelGroup()
        self.enableTunnelGroup()
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data == ""):
            data = {
                "name": self.overlay_name,
                "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                },
                "match": {
                    "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name
                },
                "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                },
                "wanPorts": {
                    "primary": self.wanport_pri,  # MPLS, INET1,2,3
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                },
                "bondingPolicy": 3,
                "useBackupOnBrownout": False,
                "pathLoading": 1,
                "minFecPercentage": 0,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 2,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "trafficClass": "1",
                "boostTraffic": False,
                "overlayFallbackOption": "3",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "local_breakout"
                    ],
                    "localBreakout": {
                        "primary": self.breakout_pri,
                        "backup": self.breakout_backup
                    },
                    "pathLoad": self.pathLoad,
                    "serviceLevelObjective": self.serviceLevelObjective,
                    "brownoutLossThreshold": self.brownoutLossThreshold,
                    "brownoutLatencyThreshold": self.brownoutLatencyThreshold,
                    "brownoutJitterThreshold": self.brownoutJitterThreshold,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": self.excludeBrownoutLinks
                },
                "zoneId": 0
            }
        elif(data == self.ol_data_hub):
            data = {
                "name": self.overlay_name,
                "topology": {
                    "topologyType": 1,
                    "hubs": [self.a_ne],
                    "useRegions": False,
                    "externalHubs": []
                },
                "match": {
                    "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name
                },
                "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                },
                "wanPorts": {
                    "primary": self.breakout_pri,  # INET1,2,3
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                },
                "bondingPolicy": 3,
                "useBackupOnBrownout": False,
                "pathLoading": 1,
                "minFecPercentage": 0,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 2,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "trafficClass": "1",
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "local_breakout", "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                        "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                                    ],
                        "backup": [str(self.wan_labels[self.drive_data['wan_labels'][2]])]
                    },
                    "pathLoad": 2,
                    "serviceLevelObjective": 2,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": self.brownoutLatencyThreshold,  # 150
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": self.excludeBrownoutLinks
                },
                "hubInternetPolicies": {
                    self.a_ne: {
                        "policyList": [
                            "local_breakout"
                        ],
                        "localBreakout": {
                            "primary": [
                                str(self.wan_labels[self.drive_data['wan_labels'][3]])
                            ],
                            "backup": []
                        },
                        "pathLoad": 2,
                        "serviceLevelObjective": 2,
                        "brownoutLossThreshold": 0,
                        "brownoutLatencyThreshold": 0,
                        "brownoutJitterThreshold": 0,
                        "bandwidthThreshold": 80,
                        "excludeBrownoutLinks": self.excludeBrownoutLinks
                    }
                },
                "zoneId": 0
            }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)
        self.step.genStep("Verify overlay(count:1)/underlay(count:4) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun)

    def synchronizeApplianceConfiguration(self):
        self.step.genStep("Synchronize spa and spb on gms.")
        resync_data = {"ids": ["0.NE", "1.NE"]}
        postGmsRestSession("applianceResync", resync_data)

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def getBondedTunnelID(self):
        ret = self.spsessions[0].execute("show tunnel %s" % self.tunnel_overlay)
        self.bondedTunnelID = re.findall(r'ID:\s+(\S+)', ret)[0]

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def getBestLink(self, spsession, overlay, linkClass=1):
        ret = spsession.execute("show tunnel %s" % overlay)
        link = ''
        if linkClass == 1:
            link = "tunnel_" + re.findall("\(%s(.*\)\(\*\)\(\$\))" % "tunnel_", ret)[0].split(")(*)($)")[0]
        elif linkClass == 2:
            #Get second best link
            link = "tunnel_" + re.findall("\(%s(.*\)\(\*\)\(\$\))" % "tunnel_", ret)[0].split(")(*)($)")[0]
        return link

    def verifyDelayJitterLossIntroduced(self, spsession, tunnel_id):
        flag = False
        for i in range(5):
            if ("8.1.9" in self.getCurrentVersion(spsession)):
                if flag == verifyDelayJitterLossByTunbug819(spsession=spsession, tunnel_id=tunnel_id, delay_jitter_loss=self.delay_jitter_loss):
                    self.step.genInfo("self.delay_jitter_loss819:%s" % self.delay_jitter_loss)
                    time.sleep(10)
                else:
                    flag = True
                    break
            else:
                if flag == verifyDelayJitterLossByTunbug(spsession=spsession, tunnel_id=tunnel_id, delay_jitter_loss=self.delay_jitter_loss):
                    self.step.genInfo("self.delay_jitter_loss:%s" % self.delay_jitter_loss)
                    time.sleep(10)
                else:
                    flag = True
                    break
        assert_true(flag)

    def verifyBondedTunnelDetails(self):
        self.bondedTunnel = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.step.genInfo('Get interface tunnel %s configuration' % self.bondedTunnel)
        response = self.spsessions[0].execute("show int tunnel %s" % self.bondedTunnel)
        return response

    def _get_iface_ids(self, ids, tunbug_res, spsession):
        """
        :param ids:(str) ids of interfaces
            Eg: "2 4 6"
        :param tunbug_res:(str) tunbug not1 command result
        :return:(list)interface names

        Owner: Daneswari.
        """
        for i in range(20):
            # dict([(id,iface1), (id,iface2)])
            ids_ifaces  = dict(re.findall("(\d+)\s+/(\w+)", tunbug_res))
            try:
                interfaces = [ids_ifaces[key] for key in ids.split()]
                break
            except KeyError as missed_id:
                self.step.genInfo("id not found so running tunbug agaian, Exception: key error: " + str(missed_id))
                time.sleep(60)
                tunbug_res = spsession.execute("tunbug not1")
        self.step.genInfo("Result of ids and interface: " + str(interfaces))
        return interfaces

    def verifyBreakoutLink(self, spsession):
        best_inet_info = spsession.execute("tunbug not1")
        self.step.genInfo(best_inet_info)
        if self.expOl:
            act_ol = re.findall(r'Overlay (.*): bw', best_inet_info)[0]
            self.step.genInfo("act_ol:%s" % act_ol)
            assert_equal(act_ol, self.expOl)
        if self.bw_crossed:
            act_bw_crossed = re.findall(r'bw-crossed mask (.*), inet_fallthru_next_policy', best_inet_info)[0]
            self.step.genInfo("act_bw_crossed:%s" % act_bw_crossed)
            # assert_equal(act_bw_crossed, self.bw_crossed)
            assert_true(self.bw_crossed in act_bw_crossed)

        if self.inet_fallthru_next_policy:
            act_inet_fallthru_next_policy = re.findall(r'inet_fallthru_next_policy (.*)\r', best_inet_info)[0]
            self.step.genInfo("act_inet_fallthru_next_policy:%s" % act_inet_fallthru_next_policy)
            assert_equal(act_inet_fallthru_next_policy, self.inet_fallthru_next_policy)

        if self.decisionCount:
            act_decision_count = re.findall(r'Decision-count (.*), actual', best_inet_info)[0]
            self.step.genInfo("act_decision_count:%s" % act_decision_count)
            assert_equal(act_decision_count, self.decisionCount)
        if self.bkupDisiCount:
            act_bkupDisiCount = re.findall(r'Bkup-decision-count (.*), actual', best_inet_info)[0]
            self.step.genInfo("act_bkupDisiCount:%s" % act_bkupDisiCount)
            assert_equal(act_bkupDisiCount, self.bkupDisiCount)

        if self.inet_link_rank_based:
            act_inet_link_rank_based = re.findall(r'Internet links ranked based on (.*)\r', best_inet_info)[0]
            self.step.genInfo("act_inet_link_rank_based:%s" % act_inet_link_rank_based)
            assert_equal(act_inet_link_rank_based, self.inet_link_rank_based)

        if self.priList:
            #act_pri_list_ids = re.findall(r'Primary list\(after brownout\): (.*) \r', best_inet_info)[0]
            act_pri_list_ids = re.findall(r'Primary list\(after brownout.*\): (.*) \r', best_inet_info)[0]
            act_pri_list = self._get_iface_ids(act_pri_list_ids, best_inet_info, spsession)
            self.step.genInfo("act_pri_list:%s" % act_pri_list)
            assert_equal(act_pri_list, self.priList)
        if self.bkupList:
            #act_bkup_list_ids = re.findall(r'Backup list\(after brownout\): (.*) \r', best_inet_info)[0]
            act_bkup_list_ids = re.findall(r'Backup list\(after brownout.*\): (.*) \r', best_inet_info)[0]
            act_bkup_list = self._get_iface_ids(act_bkup_list_ids, best_inet_info, spsession)
            self.step.genInfo("act_bkup_list:%s" % act_bkup_list)
            assert_equal(act_bkup_list, self.bkupList)
        if self.brown_loss:
            act_brown_loss = re.findall(r'Brownout thresholds: LOSS (.*).000000%,', best_inet_info)[0]
            self.step.genInfo("act_brown_loss:%s" % act_brown_loss)
            assert_equal(act_brown_loss, self.brown_loss)
        if self.brown_latency:
            act_brown_latency = re.findall(r', LATENCY (.*)ms,', best_inet_info)[0]
            self.step.genInfo("act_brown_latency:%s" % act_brown_latency)
            assert_equal(act_brown_latency, self.brown_latency)
        if self.brown_jitter:
            act_brown_jitter = re.findall(r'ms, JITTER (.*)ms\r', best_inet_info)[0]
            self.step.genInfo("act_brown_jitter:%s" % act_brown_jitter)
            assert_equal(act_brown_jitter, self.brown_jitter)

    def startOverlayManager(self, mode="gre", autoReclassifyValues = 60, pollingInterval = 60,
                            retryCount=30,dscp="be",autoMaxBandwidth=True,reorderWait=100,selectedFec="disable",
                            autoMtu=True, mtu=800,fecRatio=10,coalesceEnabled=True,coalesceWait=0,
                            jitter=0,latency=0,lossVal=0,fastfailWaitBase=150,fastfailWaitRtt=5,overlayManer=True):
        self.step.genInfo("Configure tunnel setting.")
        overlay_manager = {
            "tunnelMode": "ipsec",
            "ipsecUdpPortIncrement": 1000,
            "ipsecPresharedKey": None,
            "pollingInterval": pollingInterval,
            "overlayPaused": False,
            "ipsecUdpGlobalPort": 10002,
            "enableIpslaRuleOrchestration": True,
            "overwriteExistingTunnels": True,
            "autoReclassifyValues": autoReclassifyValues,
            "enable": overlayManer,
            "resetAllFlows": False,
            "settings": {}
        }
        for i in range(1, 4):
            overlay_manager["settings"][str(i)] = {
                "admin": "up",
                "retryCount": retryCount,
                "dscp": dscp ,
                "autoMaxBandwidth": autoMaxBandwidth,
                "mode": mode,
                "autoMtu": autoMtu,
                "mtu": mtu,
                "coalesceEnabled": coalesceEnabled,
                "coalesceWait": coalesceWait,
                "reorderWait": reorderWait,
                "selectedFec": selectedFec,
                "fecMaxRatio": fecRatio,
                "udpDestinationPort": 4163,
                "udpFlows": 256,
                "ipsecAntiReplayWindow": "1024",
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "",
                "jitter": jitter,
                "latency": latency,
                "lossVal": lossVal,
                "fastfailWaitBase": fastfailWaitBase,
                "fastfailWaitRtt": fastfailWaitRtt
            }
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager)
        self.step.genInfo(res)

    def configLicense(self, data=""):
        self.step.genInfo("Change '%s' License & Registration EdgeConnect Boost enable." % self.overlay_name)
        if (data==""):
            data = {
                "license": {
                    "mini": {
                        "enable": False
                    },
                    "plus": {
                        "enable": False
                    },
                    "boost": {
                        "enable": False,
                        "bandwidth": 0
                    }
                 }
            }

        res = appliancePost(RestURL.SPPORTAL_LICENSE, data)
        self.step.genInfo(res)
        self.step.genInfo("Wait for 15 secs.")
        time.sleep(15)

    def enableTunnelGroup(self,tunnelGroMan="false"):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn off tunnel groups manager
        :return:
        """
        data = {
            "enable": tunnelGroMan
        }
        try:
            res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)
            self.step.genInfo(res)
        except:
            # tunnnel group is disabled from 9.0.4 gms
            logging.info("Tunnel groups not available from GMS 9.0.4 onwards so no need to disable tunnel group")

    def verifyFlowsCount(self, expected, dst_ip, src_ip, loops=5, interval=10, ports=['0'], sp_index=0):
        self.step.genStep("Verify %s flows are generated(ports: %s)." % (expected, ports))
        for i in range(loops):
            flows_rest = applianceGetBySp(RestURL.FLOWS, self.sps[sp_index])['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            for port in ports:
                self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and src_ip in [x[9]] and dst_ip in [x[16]]]
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port=0, index=0, sp_index=0):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        self.step.genStep("Get flow details(port: %s)." % port)
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), self.sps[sp_index])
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
        self.step.genInfo("Flow Detail Rest info: %s" % details['General'])
        return details

    def verifyFlowDetail(self, dst_ip, count=1, index=0, sp_index=0):
        assert_true(self.verifyFlowsCount(count, dst_ip, src_ip=self.tgb_eth1, ports=[self.port], sp_index=sp_index))
        details = self.getFlowDetailRest(self.port, index, sp_index=sp_index)
        act_details = details['General'] 
        self.step.genInfo("Debug1:\n{}".format(details))

        if self.route_ol:
            self.step.genInfo("Route-Overlay, act: %s, exp: %s." % (
                act_details['Route']['Overlay'], self.route_ol))
            assert_equal(act_details['Route']['Overlay'], self.route_ol)
        if self.config_tx:
            self.step.genInfo("Route-Configured Tx Action, act: %s, exp: %s." % (
                act_details['Route']['Configured Tx Action'], self.config_tx))
            assert_equal(act_details['Route']['Configured Tx Action'], self.config_tx)
        if self.tx_action:
            self.step.genInfo("Route-Configured Tx Action, act: %s, exp: %s." % (
                act_details['Route']['Tx Action'], self.tx_action))
            assert_equal(act_details['Route']['Tx Action'], self.tx_action)
        if self.rx_action:
            self.step.genInfo("Route-Rx Action, act: %s, exp: %s." % (
                act_details['Route']['Rx Action'], self.rx_action))
            assert_equal(act_details['Route']['Rx Action'], self.rx_action)
        if self.tx_reason:
            self.step.genInfo("Route-Tx Reason, act: %s, exp: %s." % (
                act_details['Route']['Tx Reason'], self.tx_reason))
            assert_equal(act_details['Route']['Tx Reason'], self.tx_reason)
        if self.lan_tx_action:
            self.step.genInfo("Route-LAN Tx Action, act: %s, exp: %s." % (
                act_details['Route']['LAN Tx Action'], self.lan_tx_action))
            assert_equal(act_details['Route']['LAN Tx Action'], self.lan_tx_action)
        if self.best_reason:
            self.step.genInfo("Route-Best internet link choice reason, act: %s, exp: %s." % (
                details['Internet']['Internet']['Best internet link choice reason'], self.best_reason))
            assert_equal(details['Internet']['Internet']['Best internet link choice reason'], self.best_reason)

        if self.route_internet_flow:
            self.step.genInfo("Route-Internet flow, act: %s, exp: %s." % (
                details['Internet']['Internet']['Internet flow'], self.route_internet_flow))
            assert_equal(details['Internet']['Internet']['Internet flow'], self.route_internet_flow)
        if self.route_wan_routing:
            self.step.genInfo("Route-WAN routing, act: %s, exp: %s." % (
                re.sub(r'\s*\(.*\)', '', act_details['Route']['WAN routing']), self.route_wan_routing))
            assert_equal(re.sub(r'\s*\(.*\)', '', act_details['Route']['WAN routing']), self.route_wan_routing)
        if self.route_lan_routing:
            self.step.genInfo("Route-LAN routing, act: %s, exp: %s." % (
                act_details['Route']['LAN routing'], self.route_lan_routing))
            assert_equal(act_details['Route']['LAN routing'], self.route_lan_routing)
        return True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def restoreTg(self):
        pass

    def rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        self.spsessions[0].close()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]

    def abortSendTraffics(self):
        for tgsess in self.tgs_info:
            cmds = ['killall ping', 'killall iperf', 'killall iperf3']
            list(map(lambda x: tgsess['tgsess'].execute(x), cmds))
        """
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")
        """

    def before(self):
        pass

    def after(self):
        pass

    def restoreAdd(self):
        pass

    def systemVxoaBestInternetBreakoutTemp(self):
        # Config overlay
        self.configOverlay(data=self.ol_data)
        self.before()
        self.step.genStep("Time sleep 60s, for stable.")
        time.sleep(60)
        self.verifyBreakoutLink(self.spsessions[1])
        self.after()

    def tearDown(self):
        self.step.genStep('Restore settings.')
        self.restoreAdd()

        rmWanemDelay(self.wanemsessions[0])
        rmWanemDelay(self.wanemsessions[1])
        closeWanemCliSession(self.wanemsessions[0])
        closeWanemCliSession(self.wanemsessions[1])
        self.abortSendTraffics()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        clearAllTgInfos(self.tgs_info)
        list(map(lambda x: x.close(), self.spsessions))
