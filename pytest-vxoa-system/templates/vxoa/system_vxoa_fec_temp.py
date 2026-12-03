import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *


class SystemVxoaFECTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Create ACL policy in SPA and SPB
    2. Add a new overlay with a specific link bonding policy and apply it to appliances.
    3. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    4. Send matched traffic from tga to tgb.
    5. Show interface bonded tunnel configured, verify fec
    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable

    def init(self):
        self.bonding_policy = None
        self.overlay_name = ""
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')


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
        self.port = "2481"
        self.acl_name = "AnyTraffic"
        self.tunnel_config = ['enable', 'no', '1:5']
        # first link - MPLS
        self.delay_jitter_loss = "0 0 0"
        #second link - Internet
        self.delay_jitter_loss_2 = "0 0 0"
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}

        self.init()

        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()

        self.__enableSubnetSharingAndAddLocal()

        #self.beyond81911 = compareApplianceVersion(self.spsessions[0], '<redacted-ip>')
        #self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing")
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def configureDelayJitterLossOnWanem(self):
        self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem1." % self.delay_jitter_loss)
        # delay jitter loss
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
        # if need config delay,jitter, or loss in wanem2
        if self.delay_jitter_loss_2 != "0 0 0":
            self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem2." % self.delay_jitter_loss_2)
            cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")
        self.step.genStep("Wait for 30s.")
        time.sleep(30)

    def verifyDelayJitterLossIntroduced(self):
        flag = False
        for i in range(5):
            if flag == self.verifyDelayJitterLossByTunbug(self.tunnel_id, self.delay_jitter_loss):
                time.sleep(10)
            else:
                flag = True
                break

        assert_true(flag)

        if self.delay_jitter_loss_2 != "0 0 0":
            flag = False
            for i in range(10):
                if flag == self.verifyDelayJitterLossByTunbug(self.tunnel_internet_id, self.delay_jitter_loss_2):
                    time.sleep(10)
                else:
                    flag = True
                    break
            assert_true(flag)

    def verifyDelayJitterLossByTunbug(self, tunnel_id, delay_jitter_loss="0 0 0"):
        self.step.genStep("Verify delay,jitter or loss is introduced via tunbug command.")
        time.sleep(30)
        response = self.spsessions[0].execute('tunbug -t -m 30 n o p %s' % tunnel_id, timeout=40)
        lines = response.splitlines()
        expected_delay = int(delay_jitter_loss.split()[0])
        expected_jitter = int(delay_jitter_loss.split()[1])
        expected_loss = float(delay_jitter_loss.split()[2])
        if bool(expected_delay):
            if not bool(expected_jitter):
                self.step.genInfo("Check avg_psb_lat")
                avg_lat = []
                for i in range(len(lines) - 2):
                    if 4 < i < 33:
                        if self.beyond81911:
                            avg_lat.append(lines[i].split()[2])
                        else:
                            avg_lat.append(lines[i].split()[1])
                avg_lat = [float(i) for i in avg_lat]
                lat = sum(avg_lat) / len(avg_lat)
                self.step.genInfo("avg_psb_lat: %s" % lat)
                if lat / expected_delay < 0.6:
                    return False
            else:
                self.step.genInfo("Check latency with jitter")
                avg_lat_jit = []
                for i in range(len(lines) - 2):
                    if 4 < i < 33:
                        if self.beyond81911:
                            avg_lat_jit.append(lines[i].split()[2])
                        else:
                            avg_lat_jit.append(lines[i].split()[1])
                avg_lat_jit = [float(i) for i in avg_lat_jit]
                lat = sum(avg_lat_jit) / len(avg_lat_jit)
                self.step.genInfo("avg_psb_lat: %s" % lat)
                if lat < expected_delay or lat > (expected_delay + expected_jitter):
                    return False

        if bool(expected_jitter) and not bool(expected_delay):
            self.step.genInfo("Check jitter without latency")
            avg_jit = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    if self.beyond81911:
                        avg_jit.append(lines[i].split()[3])
                    else:
                        avg_jit.append(lines[i].split()[7])
            avg_jit = [float(i) for i in avg_jit]
            jit = sum(avg_jit) / len(avg_jit)
            self.step.genInfo("avg_psb_jit: %s" % jit)
            if jit / expected_jitter < 0.6:
                return False

        if expected_loss != 0.0:
            self.step.genInfo("Check avg_psb_loss")
            avg_loss = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    if self.beyond81911:
                        avg_loss.append(lines[i].split()[1])
                    else:
                        avg_loss.append(lines[i].split()[4])
            avg_loss = [float(i) for i in avg_loss]
            loss = sum(avg_loss) / len(avg_loss)
            self.step.genInfo("avg_psb_loss: %s" % loss)
            if abs(loss - expected_loss) > 0.3:
                return False
        return True

    def sendIperfTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p %s &' % self.port)
        self.tga['tgsess'].execute('nohup iperf3 -c %s -t 600 -b 4.000000M -l 8K -u -p %s &' % (self.tb_para['TG2_DPIP'], self.port))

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

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []}}

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/ underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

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

    def getBondedTunnelConfiguration(self):
        self.step.genStep('Get interface tunnel %s configuration' % self.bondedTunnel)
        for i in range(10):
            self.fec_config = []
            ret = self.spsessions[0].execute("show int tunnel %s configured" % self.bondedTunnel)

            fec_cfg = re.findall(r'FEC On.*cfg.*', ret)[0].split()[2]
            self.fec_config.append(fec_cfg)

            fec_cur = re.findall(r'FEC On.*cur.*', ret)[0].split()[2]
            self.fec_config.append(fec_cur)

            fec_ratio_cur = re.findall(r'FEC Ratio.*cur.*', ret)[0].split()[2]
            self.fec_config.append(fec_ratio_cur)

            self.step.genInfo('FEC On(cfg), Expected: %s; Actual: %s' % (self.tunnel_config[0], self.fec_config[0]))
            self.step.genInfo('FEC On(cur), Expected: %s; Actual: %s' % (self.tunnel_config[1], self.fec_config[1]))
            self.step.genInfo('FEC Ratio(cur), Expected: %s; Actual: %s' % (self.tunnel_config[2], self.fec_config[2]))

            if self.fec_config == self.tunnel_config:
                    break
            else:
                self.step.genStep('Wait for 10 secs.')
                time.sleep(10)

        assert_equal(self.tunnel_config, self.fec_config)

    def __getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def verifyFEC(self):
        for i in range(10):
            if self.verifyFlowsCount(2, self.tga['datapath_ip'], self.tgb['datapath_ip'], ports=self.port) == True:
                break
            else:
                self.__abortSendTrafficsByIperf()
                self.clearFlows()
                self.verifyFlowEmpty()
                self.sendIperfTraffic()

        self.step.genStep('Verify the ratio WTX_BYTES/ OHEAD_WTX_BYTES is in range [%s,%s]' %
                          (self.ratio_low, self.ratio_high))
        for i in range(30):
            logging.info("Iteration: %s/30" % (i+1))
            k = appliancePost(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.bondedTunnel, "filter": "0"})
            self.k_data = k['WTX_BYTES'][0][1]
            self.k_overhead = k['OHEAD_WTX_BYTES'][0][1]
            self.step.genInfo('WTX_BYTES: %s OHEAD_WTX_BYTES: %s' % (self.k_data, self.k_overhead))

            if self.k_data != 0 and self.k_overhead != 0 and \
                    self.ratio_low <= self.k_data / self.k_overhead <= self.ratio_high:
                break
            else:
                self.step.genStep('Wait for 10 secs.')
                time.sleep(10)

        assert_true(self.ratio_low <= self.k_data / self.k_overhead <= self.ratio_high)

    def verifyFlowsCount(self, expected, src_ip, dst_ip, loops=5, interval=10, ports=['0']):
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
            logger.info(self.flows)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            logger.info("***************flow information*************************************")
            logger.info(self.flows['Flows'])
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i+1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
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
        self.step.genStep("Stop traffic")
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def configTunnelSetting(self):
        pass

    def changeTunnelConfig(self):
        self.tunnel_config = ['yes', 'yes', '1:5']

    def systemVxoaFECTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.__abortSendTrafficsByIperf()
        self.clearFlows()
        self.verifyFlowEmpty()
        self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        time.sleep(3)
        # get bondedTunnel name
        self.bondedTunnel = self.__getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.tunnel_id = self.getTunnelID(self.tunnel_mpls)
        if self.overlay_name != "one_link":
            self.tunnel_internet_id = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced()
        self.verifyFEC()
        self.getBondedTunnelConfiguration()

    def systemVxoaTunnelConfigFECTemp(self,after=None):
        """
         Steps of this template:
         1. Create ACL policy in SPA and SPB
         2. Add a new overlay with a specific link bonding policy and apply it to appliances.
         3. Verify 1 overlay and 2 underlay tunnels are created and up - active.
         4. Config fec on tunnels setting:
         Packet-FEC: enable, FEC Ratio:1:2;1:20
                FEC: disable
                FEC: auto
         5. Show interface bonded tunnel configured, verify tunnels setting won't work on FEC
         6. Send matched traffic from tga to tgb.
         7. Introduce no loss
         8. Show interface bonded tunnel configured
         9. Introduce loss
         10. Show interface bonded tunnel configured
        """
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.configTunnelSetting()
        # get bondedTunnel name
        self.bondedTunnel = self.__getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.getBondedTunnelConfiguration()
        self.__abortSendTrafficsByIperf()
        self.clearFlows()
        self.verifyFlowEmpty()
        self.sendIperfTraffic()
        self.getBondedTunnelConfiguration()
        self.configureDelayJitterLossOnWanem()
        self.tunnel_id = self.getTunnelID(self.tunnel_mpls)
        if self.overlay_name != "one_link":
            self.tunnel_internet_id = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced()
        #self.changeTunnelConfig()
        self.tunnel_config = after
        self.getBondedTunnelConfiguration()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.__abortSendTrafficsByIperf()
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

