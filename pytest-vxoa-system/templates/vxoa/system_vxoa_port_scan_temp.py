import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper


class SystemVxoaPortScanTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1.Verify version beyond <redacted-ip>
    2.Apply overlays,tunnels are up
    3.Send traffic from tg1, use command:
      nmap -p 1-65535 -T4 -A -v --host-timeout 10m <TG2 datapath IP>
    4.Go to ECVA shell, run command: tunbug tl|egrep "cpkt_recv|rx_lo"
    5."cpkt_rx_lo_X" are low priority queue.Verify column Enqueue and Dequeue is increasing every second.
    5-1.If have lot of traffic run multiple times nmap traffic. Verify Full column gets some number just in low queue.
    6."cpkt_recv_nw" is high priority queue,nmap traffic should not go and make it Full.
      Verify Full colum no number with nmap.
    author: zdai

    eg.
        Name                    | Size|  Len|Event|    Full|  Enqueue|     Dequeue|   Activated

    cpkt_recv_nw                | 2000|    0|    1|       0|   965874|      965874|           0
    cpkt_rx_lo_0                |  500|    0|    1|       0|    94084|       94084|           0
    cpkt_rx_lo_1                |  500|    0|    1|       0|    54888|       54888|           0
    ...
    cpkt_rx_lo_15               |  500|    0|    1|       0|    39206|       39206|           0
    cpkt_recv_tunnel_pkt        | 4096|    0|    1|       0|   887476|      887476|           0
    cpkt_recv_tunnel_hi_pkt     | 4096|    0|    1|       0|     4159|        4159|           0
    cpkt_recv_control_pkt       | 1024|    0|    1|       0|     4214|        4214|           0
    cpkt_recv_misc_control_pkt  | 1024|    0|    1|       0|        0|           0|           0
    cpkt_recv_decoal_pkt        | 4096|    0|    1|       0|   887421|      887421|           0
    cpkt_recv_inner_pkt         | 8192|    0|    1|       0|  1044672|     1044672|           0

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
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.isBrownout = True
        #self.port = "1-65535"
        self.port = "2481"
        self.acl_name = "AnyTraffic"

        self.spa_test_version = None
        self.spb_test_version = None
        self.overlayType = None
        self.beyond901 = compareApplianceVersion(self.spsessions[0], '9.0.1')
        self.spa_current_version = self.getCurrentVersion(self.spsessions[0])
        self.spb_current_version = self.getCurrentVersion(self.spsessions[1])
        self.beyond8191=compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))

        self.delay_jitter_loss = "0 0 0"
        self.delay_jitter_loss_2 = "0 0 0"
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.final_version = os.environ[
            'INTEROP_SPECIFIC_VERSION'] if "INTEROP_SPECIFIC_VERSION" in os.environ else ApMgmGlobals.getApVer()
        self.numEntries = 0
        self.gap = 0
        self.numHosts = self.numEntries + self.gap
        self.init()

        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()
        self.tunnel_internet2 = "to_%s_Internet-Internet" % self.sps[0]['name'].upper()

        self.txIpAddr = (lab_credentials.get('ip_0693'))
        self.rxIpAddr = (lab_credentials.get('ip_0718'))
        self.we_ips = self.getWanemIPs()
        self.dp_ips = self.getDpIPs()

        self.tunnel_names=[]
        self.__enableSubnetSharingAndAddLocal()
        self.img_srv = self.drive_data['img_srv'][0]
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.img"
        self.skip_errors = True
        #self.beyondTestVersion = compareApplianceVersion(self.spssession, self.test_version)


    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def connectGms(self):
        # Appliances connect to GMS
        gms_json = {
            self.gms_ip: {
                "self": self.gms_ip,
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        for session in self.sps:
            ret=appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, session)

    def getWanemIPs(self):
        """
        Get virtual IPs of wanem used for tunnels creation
        :return:
        """
        ips = []
        for second in [192, 128]:
            sub_ips = []
            for i in range(8):
                for third in range(0, 250):
                    sub_ips.append("10.%s.%s.99" % (second+i, third))
            ips.append(sub_ips)
        return ips

    def getDpIPs(self):
        """
        Generate senders and receivers IPs.
        :return:
        """
        ips = []
        src_starter = self.txIpAddr
        dst_starter = self.rxIpAddr
        s1, s2, s3, s4 = src_starter.split(".")
        d1, d2, d3, d4 = dst_starter.split(".")
        for i in range(self.numEntries):
            ips.append(["%s.%s.%s.%s" % (s1, s2, s3, s4), "%s.%s.%s.%s" % (d1, d2, d3, d4)])
            if (int(s4) + 1) > 254:
                self.gap = self.gap + 2
                s4 = 1
                s3 = int(s3) +1
                d4 = 1
                d3 = int(d3) +1
            else:
                s4 = (int(s4) + 1)
                s3 = s3
                d4 = (int(d4) + 1)
                d3 = d3
        return ips

    def getCurrentVersion(self, session):
        """
        Get current appliance version.
        """
        response = session.execute("show version")
        if self.beyond901:
            version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        else:
            version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def upgradeSP(self, session, test_version):
        self.step.genStep("Upgrade appliance version %s using CLI." % test_version)
        self.image = appliancehelper.getLatestImageVersion(test_version)
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(session, self.image, image_url)

        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)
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

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def sendNmapTraffic(self):
        #self.abortSendTraffics()
        #self.verifyFlowEmpty()
        self.step.genStep("Send scanner traffic from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 10m %s &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send scanner traffic to %s already" % self.tb_para['TG2_DPIP'])

    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def verifyFlowEmpty(self):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.tgb['datapath_ip']))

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

    def configQosPolicy(self):
        deleteQoSPolicies(self.spsessions[0])
        self.step.genStep('Add Qos policy on spa.')
        self.spsessions[0].execute('qos-map map1 10 match matchstr any')
        self.spsessions[0].execute('qos-map map1 10 set traffic-class 2 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def verifyDelayJitterLossIntroduced(self, spsession, tunnel_id):
        flag = False
        for i in range(5):
            if self.beyond8191:
            # if ("8.1.9" in self.getCurrentVersion(spsession)):
                if flag == verifyDelayJitterLossByTunbug819(spsession, tunnel_id, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
            else:
                if flag == verifyDelayJitterLossByTunbug(spsession, tunnel_id, self.delay_jitter_loss):
                    time.sleep(10)
                else:
                    flag = True
                    break
        assert_true(flag)

    def configOverlay(self, data=""):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                                "backup": []
                                },
                    "internetPolicy": {}
                    }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

    def cancelBuildtunnel(self):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn one of them OFF
        :return:
        """
        data = {
            "enable": "false"
        }
        res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)
        self.step.genInfo(res)

    def createTunnels(self):
        # Create maximum tunnels on both ends
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up

        self.step.genStep("Use CLI to create max tunnels using the interfaces.")
        spa_wan0 = self.tb_para['SP1_APPIP']
        spd_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spd_wan1 = self.tb_para['SP4_APPIP']
        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            local_ip = spa_wan1 if i == 0 else spd_wan1
            remote_ip = spd_wan1 if i == 0 else spa_wan1
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)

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
            sess.execute("system router %s ip %s label %s" % (route_name_lan[0], lan_ips[0], self.lan_labels[self.drive_data['lan_labels'][1]]))
            sess.execute("system router %s ip %s label %s" % (route_name_lan[1], lan_ips[1], self.lan_labels[self.drive_data['lan_labels'][0]]))

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan enable")

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def verifyBondedTunnelDetails(self):
        self.bondedTunnel = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.step.genStep('Get interface tunnel %s configuration' % self.bondedTunnel)
        response = self.spsessions[0].execute("show int tunnel %s" % self.bondedTunnel)
        return response

    def verifyFlowsCount(self, expected, src_ip, dst_ip, protocol=None, loops=30, interval=10):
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
        # self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(self.spsessions[0])
            if expected == 0 and self.flows['Result'] == False:
                return True
            if protocol != None:
                self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([x['ip1'], x['ip2']]) == sorted([src_ip, dst_ip]) and x['protocol'] in protocol]
            else:
                self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]

            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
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

    def get_queue(self, spsession, vericolumn="Full-lowque",veriqueue="low"):
        self.step.genStep("Check queue on appliance....")
        self.spsession_shell.execute("clear")
        tmp = self.spsession_shell.execute('tunbug tl|grep -E "cpkt_recv|rx_lo"')
        lines = tmp.splitlines()
        low_que_act = []
        j = 0
        # Name,j=0
        # Full-lowque,j=5
        # Enqueue-lowque,j=6
        # Dequeue-lowque,j=7
        if vericolumn == "Full-lowque":
            j = 5
        elif vericolumn == "Enqueue-lowque":
            j = 6
        elif vericolumn == "Dequeue-lowque":
            j = 7
        elif vericolumn == "Name":
            j = 0

        if j == 0:
            if veriqueue == "low":
                for i, info in enumerate(lines):
                    if 0 < i < 17:
                        low_que_act.append(info.split()[j])
                    else:
                        pass
            elif veriqueue == "high":
                for i, info in enumerate(lines):
                    if i == 0:
                        low_que_act.append(info.split()[j])
                    else:
                        pass
            #self.step.genInfo("low_que_act:%s" % low_que_act)
            return low_que_act
        else:
            if veriqueue == "low":
                for i, info in enumerate(lines):
                    if 0 < i < 17:
                        low_que_act.append(int(re.findall('\d*', info.split()[j])[0]))
                    else:
                        pass
            elif veriqueue == "high":
                for i, info in enumerate(lines):
                    if i == 0:
                        low_que_act.append(int(re.findall('\d*', info.split()[j])[0]))
                    else:
                        pass
            #self.step.genInfo("low_que_act:%s" % low_que_act)
            return low_que_act

    def upgradeSP(self, session, test_version):
        self.step.genStep("Upgrade appliance version %s using CLI." % test_version)
        self.image = appliancehelper.getLatestImageVersion(test_version)
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(session, self.image, image_url)

        self.step.genInfo("Wait for 10 seconds.")
        time.sleep(10)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(test_version in self.getCurrentVersion(session))

    def abortSendTraffics(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tga['tgsess'].execute("killall nmap")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall nmap")
        self.clearFlows()
        self.verifyFlowEmpty()

    def systemVxoaPortScanTemp(self):
        pass

    def tearDown(self):
        try:
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            self.step.genStep('Restore all settings.')
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.abortSendTraffics()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)