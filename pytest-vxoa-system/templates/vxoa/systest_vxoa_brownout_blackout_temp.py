import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *


class SystemVxoaBrownoutBlackoutTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Create ACL policy in SPA and SPB
    2. Add a new overlay with brownout or blackout under different bonding policies and apply it to appliances.
    3. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    4. Send matched traffic from tga to tgb.
    5. Show interface bonded tunnel status
    6. Verify related configuration updated
    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.bonding_policy = None
        self.overlay_name = ""

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.isBrownout = True
        self.link_id = {}
        self.port = "2481"
        self.acl_name = "AnyTraffic"
        # first link
        self.delay_jitter_loss = "0 0 0"
        #second link
        self.delay_jitter_loss_2 = "0 0 0"
        self.brownoutConfig = {'loss': 0, 'latency': 0, 'jitter': 0}
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.path_tx_state = ['Send', 'Short Idle', 'Long Idle']
        self.path_rx_state = ['Receive', 'Idle']
        self.path_state = ['Active', 'Short Idle', 'Long Idle', "Down"]
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond8195 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0360')))
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.init()

        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        self.__enableSubnetSharingAndAddLocal()

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.indexes = ['a', 'b']
        for idx in self.indexes:
            data = applianceGetByIndex(RestURL.SYSTEM, idx)
            if "vrf" in data['auto_subnet']:
                data['auto_subnet']['vrf']['0']["add_local_lan"] = True
                data['auto_subnet']['vrf']['0']["add_local_wan"] = True
            else:
                data['auto_subnet']["add_local_lan"] = True
                data['auto_subnet']["add_local_wan"] = True
            appliancePostByIndex(RestURL.SYSTEM, data, idx)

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

    def configOverlayWithTwoPrimaryAndBrownout(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': True,  # Blackout:False ; Brownout:True
                "brownoutThresholds": {"loss": self.brownoutConfig['loss'],
                                       "latency": self.brownoutConfig['latency'],
                                       "jitter": self.brownoutConfig['jitter']},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        time.sleep(30)

        self.getBondedTunnelID()

    def configOverlayWithOnePrimaryAndBrownout(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': True,  # Blackout:False ; Brownout:True
                "brownoutThresholds": {"loss": self.brownoutConfig['loss'],
                                       "latency": self.brownoutConfig['latency'],
                                       "jitter": self.brownoutConfig['jitter']},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        time.sleep(30)

        self.getBondedTunnelID()

    def configOverlayWithTwoPrimaryAndBlackout(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        time.sleep(30)

        self.getBondedTunnelID()

    def configOverlayWithOnePrimaryAndBlackout(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        time.sleep(30)

        self.getBondedTunnelID()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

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

    def verifyDelayJitterLossIntroduced(self, isAllZero=False):
        flag = False
        if isAllZero: self.delay_jitter_loss = "0 0 0"
        for i in range(20):
            if self.beyond819:
                if flag == verifyDelayJitterLossByTunbug819(self.spsessions[0], self.tunnel_id, isAllZero, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
            else:
                if flag == verifyDelayJitterLossByTunbug(self.spsessions[0], self.tunnel_id, isAllZero, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
        assert_true(flag)

        if self.delay_jitter_loss_2 != "0 0 0":
            flag = False
            if isAllZero: self.delay_jitter_loss_2 = "0 0 0"
            for i in range(20):
                if self.beyond819:
                    if flag == verifyDelayJitterLossByTunbug819(self.spsessions[0], self.tunnel_internet_id, isAllZero,
                                                                self.delay_jitter_loss_2):
                        time.sleep(10)
                    else:
                        flag = True
                        break
                else:
                    if flag == verifyDelayJitterLossByTunbug(self.spsessions[0], self.tunnel_internet_id, isAllZero,
                                                             self.delay_jitter_loss_2):
                        time.sleep(10)
                    else:
                        flag = True
                        break

            assert_true(flag)

    def after(self):
        self.removeWanemLatencyJitterLoss()
        if not self.beyond819 and int(self.delay_jitter_loss.split()[0]) != 0 and int(self.delay_jitter_loss.split()[1]) != 0 and int(self.delay_jitter_loss.split()[2]) != 0:
                pass
        else:
            self.verifyDelayJitterLossIntroduced(True)
        if self.overlay_name == "two_pri_links":
            self.tunnel_black_brown_green_current_list = [['0x0', '0x0', '0x3', '0x3']]
        else:
            self.tunnel_black_brown_green_current_list = [['0x0', '0x0', '0x3', '0x1'], ['0x0', '0x0', '0x3', '0x2']]

        self.bonded_state_brown_latency_loss_jitter = ['0', '0', '0', '0']
        time.sleep(30)
        self.verifyBondedTunnelDetails()

    def removeWanemLatencyJitterLoss(self):
        self.step.genStep('Reduce Latency/Jitter/Loss to 0 on wanem1')
        rmWanemDelay(self.wanemsessions[0])

        if self.delay_jitter_loss_2 != "0 0 0":
            self.step.genStep('Reduce Latency/Jitter/Loss to 0 on wanem2')
            rmWanemDelay(self.wanemsessions[1])

        time.sleep(40)

    def verifyPathcharStateForOverlayAndUnderlay(self):
        self.step.genStep('Verify %s Path char state' % self.tunnel_overlay)
        self.verifyPathcharState(self.tunnel_overlay, [self.path_tx_state[0]], self.path_rx_state[0])
        self.step.genStep('Verify %s Path char state' % self.tunnel_mpls)
        self.verifyPathcharState(self.tunnel_mpls, [self.path_tx_state[0]], self.path_rx_state[0])
        self.step.genStep('Verify %s Path char state' % self.tunnel_internet)
        if self.beyond8195 and self.overlay_name == "two_links":
            # only primary link: send receive; backup link: short/long idle idle
            self.verifyPathcharState(self.tunnel_internet, [self.path_tx_state[1], self.path_tx_state[2]], self.path_rx_state[1])
        else:
            self.verifyPathcharState(self.tunnel_internet, [self.path_tx_state[0]], self.path_rx_state[0])

    def verifyPathcharState8196ForOverlayAndUnderlay(self):
        self.step.genStep('Verify %s Path char state' % self.tunnel_overlay)
        self.verifyPathchar(self.tunnel_overlay, [self.path_state[0]])
        self.step.genStep('Verify %s Path char state' % self.tunnel_mpls)
        self.verifyPathchar(self.tunnel_mpls, [self.path_state[0]])
        #self.step.genStep('Verify %s Path char state' % self.tunnel_internet)
        #self.verifyPathchar(self.tunnel_internet, [self.path_state[0]])

    def verifyPathcharStateAfterIntroducedForOverlayAndUnderlay(self):
        self.step.genStep('Verify %s Path char state' % self.tunnel_overlay)
        self.verifyPathcharState(self.tunnel_overlay, [self.path_tx_state[0]], self.path_rx_state[0])
        self.step.genStep('Verify %s Path char state' % self.tunnel_mpls)
        self.verifyPathcharState(self.tunnel_mpls, [self.path_tx_state[0]], self.path_rx_state[0])
        self.step.genStep('Verify %s Path char state' % self.tunnel_internet)
        self.verifyPathcharState(self.tunnel_internet, [self.path_tx_state[0]], self.path_rx_state[0])

    def verifyPathcharStateAfterStopTrafficForOverlayAndUnderlay(self):
        time.sleep(60)
        self.step.genStep('Verify %s Path char state' % self.tunnel_overlay)
        self.verifyPathcharState(self.tunnel_overlay, [self.path_tx_state[1]], self.path_rx_state[1])
        self.step.genStep('Verify %s Path char state' % self.tunnel_mpls)
        self.verifyPathcharState(self.tunnel_mpls, [self.path_tx_state[1]], self.path_rx_state[1])
        self.step.genStep('Verify %s Path char state' % self.tunnel_internet)
        self.verifyPathcharState(self.tunnel_internet, [self.path_tx_state[1]], self.path_rx_state[1])

    def verifyPathcharState(self, tunnel_name, tx_state, rx_state):
        for i in range(5):
            ret = self.spsessions[0].execute("show tunnel %s pathchar" % tunnel_name)
            tx = re.findall(r'Path TX state:(.*[\w\d])', ret)[0]
            rx = re.findall(r'Path RX state:(.*[\w\d])', ret)[0]
            if (tx in tx_state) and rx_state == rx:
                break
            else:
                time.sleep(5)
        if len(tx_state) == 1:
            self.step.genStep('Path TX state: expected: %s, actual: %s' % (tx_state[0], tx))
        else:
            self.step.genStep('Path TX state: expected: %s or %s, actual: %s' % (tx_state[0], tx_state[1], tx))

        self.step.genStep('Path RX state: expected: %s, actual: %s' % (rx_state, rx))

        assert_true(tx in tx_state)
        assert_equal(rx_state, rx)

    def verifyPathchar(self, tunnel_name, expect_state):
        #Pathchar state:Active , Down
        ret = self.spsessions[0].execute("show tunnel %s pathchar-state" % tunnel_name)
        actual_state = re.findall(r'Pathchar state:(\S+)', ret)[0]
        if len(expect_state) == 1:
            self.step.genStep('Path TX state: expected: %s, actual: %s' % (expect_state[0], actual_state))
        else:
            self.step.genStep('Path TX state: expected: %s or %s, actual: %s' % (expect_state[0], expect_state[1], actual_state))
        assert_true(actual_state in expect_state)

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

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")

    def tunnelDown(self):
        self.step.genStep("tunnel : %s admin down" % self.tunnel_mpls)
        self.spsessions[0].execute("interface tunnel %s admin down " % self.tunnel_mpls)

    def tunnelUp(self):
        self.step.genStep("tunnel : %s admin up" % self.tunnel_mpls)
        self.spsessions[0].execute("interface tunnel %s admin up " % self.tunnel_mpls)

    def systemVxoaBrownoutBlackoutTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        if self.isBrownout:
            if self.overlay_name == "two_pri_links":
                self.configOverlayWithTwoPrimaryAndBrownout()
            else:
                self.configOverlayWithOnePrimaryAndBrownout()
        else:
            if self.overlay_name == "two_pri_links":
                self.configOverlayWithTwoPrimaryAndBlackout()
            else:
                self.configOverlayWithOnePrimaryAndBlackout()
        self.sendIperfTraffic()

        # The state machine is refactored in <redacted-ip> & 8.2.0.0.
        # The RX state machine is removed since it is not really useful.
        if self.beyond818 and not self.beyond8196:
            self.verifyPathcharStateForOverlayAndUnderlay()
        elif self.beyond8196:
            self.verifyPathcharState8196ForOverlayAndUnderlay()

        self.configureDelayJitterLossOnWanem()

        self.tunnel_id = self.getTunnelID(self.tunnel_mpls)
        self.tunnel_internet_id = self.getTunnelID(self.tunnel_internet)

        #if introduce loss, jitter and latency at same time, and vxoa version under 819, skip this step
        if not self.beyond819 and int(self.delay_jitter_loss.split()[0]) != 0 and int(self.delay_jitter_loss.split()[1]) != 0 and int(self.delay_jitter_loss.split()[2]) != 0:
                pass
        else:
            self.verifyDelayJitterLossIntroduced(False)
        self.verifyBondedTunnelDetails()

        if self.beyond818 and not self.beyond8196:
            self.verifyPathcharStateAfterIntroducedForOverlayAndUnderlay()
        elif self.beyond8196:
            self.verifyPathcharState8196ForOverlayAndUnderlay()

        self.after()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.__abortSendTrafficsByIperf()
            if self.beyond818 and not self.beyond8196:
                self.verifyPathcharStateAfterStopTrafficForOverlayAndUnderlay()
            elif self.beyond8196:
                self.verifyPathcharState8196ForOverlayAndUnderlay()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

