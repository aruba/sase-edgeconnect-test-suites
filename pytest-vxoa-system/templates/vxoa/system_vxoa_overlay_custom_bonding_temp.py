from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *


class SystemVxoaOverlayCustomBondingTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Create ACL policy in SPA and SPB
    2. Add a new overlay under custom bonding policy and apply it to appliances.
    3. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    4. Send matched traffic from tga to tgb.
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
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(['tga1', 'tgb1'], 'full')
        self.tga = self.tgs[0]  # Traffic Client A
        self.tgb = self.tgs[1]  # Traffic Server B

        self.spa_wan0 = self.tb_para["ecva-wan0-ip"]
        self.spa_wan1 = self.tb_para["ecva-wan1-ip"]
        self.spb_wan0 = self.tb_para["ecvb-wan0-ip"]
        self.spb_wan1 = self.tb_para["ecvb-wan1-ip"]


        self.gmsrest = GmsRest()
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

        self.bonding_policy = 'cb'
        self.brownoutConfig = {'loss': 0, 'latency': 0, 'jitter': 0}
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
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 800 -b 10.000000M -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgb['datapath_ip'], ports=self.port))

    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")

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
            inter_id = "rtr3"
            if sess == self.spsessions[0]:
                ip = self.spa_wan0
            else:
                ip = self.spb_wan0

        else:
            inter_id = "rtr4"
            if sess == self.spsessions[0]:
                ip = self.spa_wan1
            else:
                ip = self.spb_wan1
        conf = "" if configured else "no"
        sess.execute("%s system router %s ip %s label %s" % (conf, inter_id, ip, label))

    def configOverlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (self.bonding_policy, self.wan_ports))
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4', "cb": '5'}

        ol = {'name': self.overlay_name, "match": {"acl": self.acl_name},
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
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['AutoSFW4-ECVA', 'AutoSFW4-ECVB']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        time.sleep(90)

    def updateOverlay(self, data):
        self.step.genStep("Update and apply overlay: bonding policy %s, wan ports: %s." % (self.bonding_policy, self.wan_ports))
        self.gmsrest.updateOverlay(self.ol_id, data)
        time.sleep(90)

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

    def systemVxoaOverlayCustomBondingTemp(self):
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

    def systemVxoaOverlayCustomBondingNoTrafficTemp(self):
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

    def systemVxoaOverlayCustomBondingConfigurationTemp(self):
        self.configACLPolicy()
        self.configLabels()
        self.configOverlay()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun, loops=40, interval=20)
        self.verifyOverlayConfiguration()
        self.changeLabels()
        self.changeOverlayConfiguration()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_tun1, loops=40, interval=20)
        time.sleep(30)
        self.verifyOverlayConfigurationAgain()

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
            self.restore()
            self.restoreLabels()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

