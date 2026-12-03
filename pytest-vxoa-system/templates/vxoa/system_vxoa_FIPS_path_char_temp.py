import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp


class SystemVxoaFIPSPathCharTemp(SystemVxoaTemp,FlowsHelpers, object):
    """
    Steps of this template:
    1. Config bonded tunnel or manual underlay on Appliance A and B, with different tunnel type
    2. Add route policy to use underlay if configured a manual underlay
    3. Introduce loss/latency/jitter on one link
    4. Send traffic from tga to tgb
    5. Verify the pathchar stats on bonded tunnel and underlay tunnels
       Verify TX/RX state, idle indicator is always be 0
    6. Stop traffic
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
        self.wanemsessions = [createWanemCliSession()]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.isBrownout = True
        self.port = "2481"
        self.acl_name = "AnyTraffic"

        self.spa_test_version = None
        self.spb_test_version = None
        self.overlayType = None
        self.multiCrossConnect = {}
        self.beyond901 = compareApplianceVersion(self.spsessions[0], '9.0.1')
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

        self.init()
        self.before()
        self.connectGms()
        self.path_state = ['Active', 'Short Idle', 'Long Idle', "Down"]
        #self.beyond901 = compareApplianceVersion(self.spsessions[0], '9.0.1')
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.vxoa_beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))
        self.curr_gms_ver = GmsTestGlobals.getGMSVersion()
        self.gms_beyond904 = compareVersion(self.curr_gms_ver, '9.0.4')
        #self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].lower(), self.overlay_name)
        # self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        # self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        # self.tunnel_mpls_inter = "to_%s_MPLS-Internet" % self.sps[1]['name'].upper()
        # self.tunnel_inter_mpls = "to_%s_Internet-MPLS" % self.sps[1]['name'].upper()
        # self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        # self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()
        # self.tunnel_internet2 = "to_%s_Internet-Internet" % self.sps[0]['name'].upper()
        # self.tunnel_mpls_inter2 = "to_%s_MPLS-Internet" % self.sps[0]['name'].upper()
        # self.tunnel_inter_mpls2 = "to_%s_Internet-MPLS" % self.sps[0]['name'].upper()
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].lower()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].lower()
        self.tunnel_mpls_inter = "to_%s_MPLS-Internet" % self.sps[1]['name'].lower()
        self.tunnel_inter_mpls = "to_%s_Internet-MPLS" % self.sps[1]['name'].lower()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].lower(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].lower()
        self.tunnel_internet2 = "to_%s_Internet-Internet" % self.sps[0]['name'].lower()
        self.tunnel_mpls_inter2 = "to_%s_MPLS-Internet" % self.sps[0]['name'].lower()
        self.tunnel_inter_mpls2 = "to_%s_Internet-MPLS" % self.sps[0]['name'].lower()
        self.__enableSubnetSharingAndAddLocal()
        self.img_srv = self.drive_data['img_srv'][0]
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.img"
        #self.beyondTestVersion = compareApplianceVersion(self.spssession, self.test_version)
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = [x['nePk'] for x in self.appliances]
        self.allspsessions = []
        self.spsession = {}
        #self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess

        # with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/fips_eca_dep.json") as f:
        #     data=f.read()
        # self.eca_dep_data = json.loads(data)
        # with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/fips_ecb_dep.json") as f:
        #     data=f.read()
        # self.ecb_dep_data= json.loads(data)

        

    def before(self):
        pass

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['s', 'p']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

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
        self.cfgWanCloudDelayJitterLoss1(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0","eth1","eth3")
        # if need config delay,jitter, or loss in wanem2
        if self.delay_jitter_loss_2 != "0 0 0":
            self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem2." % self.delay_jitter_loss_2)
            self.cfgWanCloudDelayJitterLoss1(self.wanemsessions[0], self.delay_jitter_loss_2, "0 0 0","eth2","eth4")
        self.step.genStep("Wait for 30s.")
        time.sleep(30)

    def cfgWanCloudDelayJitterLoss1(self,wanemsession, eth1_cfg, eth2_cfg,eth1,eth2):
        """
        wanemsession: cli session to wanem
        eth1_cfg, eth2_cfg: "'delay' 'jitter' 'loss' ", e.g. "20 20 0.5"
        format: cloud frominterface tointerface [delay [jitter [loss]]]
        e.g. cloud eth0 eth1 30 0 0.8
             cloud eth1 eth0 40 10 2.0
        """
        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        # old: labtools:/export/home/sqa/tools
        # new: sponges1:/sqa/tools
        # part1
        cmds1 = ['mkdir /tools', 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
                 'cd /tools/lib']
        for cmd in cmds1:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)

        # part2
        logging.info('Execute cmd: %s' % 'ls')
        ret = wanemsession.execute('ls')
        logging.info('Response: %s' % ret)
        if 'kwanem.FC%s.ko' % version in ret:
            cmd_insmod = 'insmod kwanem.FC%s.ko' % version
            cmd_remove = 'rm -rf config kwanem.FC%s.ko' % version
        else:
            cmd_insmod = 'insmod kwanem.ko'
            cmd_remove = 'rm -rf config kwanem.ko'

        # part3
        cmds2 = [cmd_insmod,
                 'cd /root',
                 'echo -ne "cloud %s %s %s\ncloud %s %s %s\n" > config' % (eth1,eth2,eth1_cfg, eth2,eth1,eth2_cfg),
                 'cat config > /proc/kwanem/config',
                 'umount /tools', cmd_remove, 'cat /proc/kwanem/config_matrix']
        for cmd in cmds2:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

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

    def connectGms(self):
        # Config ospfreg-ecva connect with GMS
        gms_json = {
            (lab_credentials.get('ip_2256')): {
                "self": (lab_credentials.get('ip_2256')),
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        for session in self.sps:
            ret=appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, session)
        #ret = appliancePost(RestURL.GMS_REACHABILITY, gms_json, other_app='no')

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
        deleteTunnel(self.spsessions)
        if not self.gms_beyond904 and not self.vxoa_beyond9030:
            self.delTunnelGroup()
            self.cancelBuildtunnel()
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]]),
                                         str(self.wan_labels[self.drive_data['wan_labels'][1]])],
                                "backup": [],
                                "multiCrossConnect": self.multiCrossConnect
                                },
                    "internetPolicy": {}
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        if not self.gms_beyond904 and not self.vxoa_beyond9030:
            self.cancelBuildtunnel()
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        if(self.overlayType == "Cross"):
            self.step.genStep("Verify overlay(count:1)/underlay(count:4) tunnels are applied by overlay.")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=5)
        else:
            self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

    def configOverlayWithOnePrimary(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "multiCrossConnect": self.multiCrossConnect
                             },
                "internetPolicy": {}
                }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        if (self.overlayType == "Cross"):
            self.step.genStep("Verify overlay(count:1)/underlay(count:4) tunnels are applied by overlay.")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=5)
        else:
            self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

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
        self.step.genStep('Get interface tunnel %s configuration' % self.bondedTunnel)
        response = self.spsessions[0].execute("show int tunnel %s" % self.bondedTunnel)
        return response

    def verifyPathchar(self,spsession, veriType=None, txstate="Send",rxstate="Receive",pathstate="Default"):
        """
        Verify pathchar or fastfail.
        :param veriType:fastfail or None(path-char)
        :param txstate:spa's path-char TXstateCur
        :param pathstate:If version was 8.1.7, it can't verify pathchar, pathsate is Default
        :return:
        """
        time.sleep(60)
        if (spsession == self.spsessions[1]):
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay2)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay2)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay2, linkClass=2)
        else:
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay, linkClass=2)

        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]

        spaTunnelName = []
        spbTunnelName = []
        for i,info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i,info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
            #self.step.genInfo("Verify on spa")
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")
            if(veriType=='fastfail'):
                self.step.genStep("Verify fastfail on tunnel %s" % tunnelname)
                tmp = spsession.execute("show int tunnel %s fastfail" % tunnelname)
                if(i==0):
                    self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")
                else:
                    if (self.latencyExp != 0 or self.lossExp != 0 or self.jitterExp != 0 ):
                        if (tunnelname != self.bestLink):   #tunnelname == self.bestLink
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp,
                                                statusExp="BROWNOUT")
                        else:
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp)
                    else:
                        self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp, jitterExp=self.jitterExp)

            else:
                self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
                spsession.execute("no cli session paging enable")
                tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
                if ("8.1.7" in self.getCurrentVersion(spsession)):
                    if txstate=="Send":
                        txstate = "Default"

                    if i==0:
                        a = ' '.join(tmp.split())
                        state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                        assert_equal(state, txstate)
                    else:
                        a = ' '.join(tmp.split())
                        state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                        assert_equal(state, "Default")
                else:
                    aTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', tmp)[0]
                    aRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', tmp)[0]
                    assert_equal(aTXstateCur, txstate)
                    othersession.execute("no cli session paging enable")
                    btmp = othersession.execute("show int tunnel %s pathchar" % applianceb_list[i])
                    # b = ' '.join(btmp.split())
                    bTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', btmp)[0]
                    bRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]

                    if (txstate == "Send"):
                        assert_equal(bRXstateCur, "Receive")
                    elif (txstate == "Short Idle" or txstate == "Long Idle"):
                        assert_equal(bRXstateCur, "Idle")

                    if (bTXstateCur == "Send"):
                        assert_equal(aRXstateCur, "Receive")
                    elif (bTXstateCur == "Short Idle" or bTXstateCur == "Long Idle"):
                        assert_equal(aRXstateCur, "Idle")
                    TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                    RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                    assert_equal(TXfailedCur, '0')
                    assert_equal(RXfailedCur, '0')

    def verifyPathcharState(self, spsession, veriType=None, pathState="Active"):
        # Pathchar state:Active ,short Idle, Long Idle, Down
        #time.sleep(60)
        if (spsession == self.spsessions[1]):
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay2)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay2)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay2, linkClass=2)
        else:
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay, linkClass=2)

        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            #spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            #spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls]
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2]

        spaTunnelName = []
        spbTunnelName = []
        for i,info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i,info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
            #self.step.genInfo("Verify on spa")
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")
            if(veriType=='fastfail'):
                self.step.genStep("Verify fastfail on tunnel %s" % tunnelname)
                tmp = spsession.execute("show int tunnel %s fastfail" % tunnelname)
                if(i==0):
                    self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")
                else:
                    if (self.latencyExp != 0 or self.lossExp != 0 or self.jitterExp != 0 ):
                        if (tunnelname != self.bestLink):   #tunnelname == self.bestLink
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp,
                                                statusExp="BROWNOUT")
                        else:
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp)
                    else:
                        self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp, jitterExp=self.jitterExp)

            else:
                self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
                spsession.execute("no cli session paging enable")
                tmp = spsession.execute("show tunnel %s pathchar-state" % tunnelname)
                actual_state = re.findall(r'Pathchar state:(.*[\w\d])', tmp)[0]
                self.step.genStep('Path TX state: expected: %s, actual: %s' % (pathState, actual_state))
                assert_true(actual_state in pathState)
                TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                assert_equal(TXfailedCur, '0')
                assert_equal(RXfailedCur, '0')

    def verifyFastfail(self, tmp, latencyExp, lossExp, jitterExp, settingExp="enable",statusExp="OK"):
        #Verify in <redacted-ip> settingExp="enable" 8.1.7 and 8.1.9 are "disable"
        a = ' '.join(tmp.split())
        Setting = re.findall(r'Setting: (.*) Status', a)[0]
        Status = re.findall(r'Status: (.*) Connectivity', a)[0]
        latencyAct = re.findall(r'Latency Threshold: (.{1}) mS ', a)
        if (latencyAct==[]):
            latencyAct = int(re.findall(r'Latency Threshold: (.{2}) mS ', a)[0])
        else:
            latencyAct = int(latencyAct[0])

        lossAct = int(float(re.findall(r'Loss Threshold: (.*) %', a)[0]))
        jitterAct = int(re.findall(r'Jitter Threshold: (.*) mS', a)[0])
        assert_equal(latencyAct, latencyExp)
        assert_equal(lossAct, lossExp/100)
        assert_equal(jitterAct, jitterExp)
        assert_equal(Setting, settingExp)
        assert_equal(Status, statusExp)

    def startOverlayManager(self, mode="gre", autoReclassifyValues = 60, pollingInterval = 60,
                            retryCount=30,dscp="be",autoMaxBandwidth=True,reorderWait=100,selectedFec="disable",
                            autoMtu=True, mtu=800,fecRatio=10,coalesceEnabled=True,coalesceWait=0,
                            jitter=0,latency=0,lossVal=0,fastfailWaitBase=150,fastfailWaitRtt=5,overlayManer=True):
        """
        Config Mode(ipsec, ipsec_udp ,gre ,udp)
        :param    pollingInterval:Idle time;  if autoMtu is False,mtu is enable
                lossVal:loss;   fastfailWaitRtt:Fastfail RTT Multiplication Factor
        :return:
        """
        self.step.genStep("Start overlay manager service.")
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
        self.step.genStep("Change '%s' License & Registration EdgeConnect Boost enable." % self.overlay_name)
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
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

    def configQTKeepAliveTime(self, keepalive=None, udp_flow_timeout=None):
        """
        Change config License & Registration on VXOA
        :param keepalive:
        :param udp_flow_timeout:
        :return:
        """
        self.step.genStep("Get System Information.")
        system_tmp = applianceGet(RestURL.SYSTEM)

        if(keepalive!=None):
            setting = {"quies_tun_ka_intvl": keepalive}
        if (udp_flow_timeout!=None):
            setting = {"udp_inact_time": udp_flow_timeout}

        self.step.genStep("Change configuretion.")
        for key, d in list(setting.items()):
            system_tmp[key] = d
        res = appliancePost(RestURL.SYSTEM, system_tmp)
        self.step.genInfo(res)
        time.sleep(5)

    def configDeployment(self,maxbw, sp='a'):
        """
        Config deployment on VXOA
        :return:
        """
        deployment = applianceGetByIndex(RestURL.DEPLOYMENT, sp)
        for intf in deployment['modeIfs']:
            if intf['devNum'] == 'rtr3' or intf['devNum'] == 'rtr4':
                intf['applianceIPs'][0]['maxBW']['outbound'] = maxbw
                break
        appliancePostByIndex(RestURL.DEPLOYMENT, deployment, sp)

    def applyTunnelGroup(self):
        tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        for intf in tunnelGroup:
            if intf['name'] == 'test123':
                groupsId = intf['id']
                self.step.genInfo("groupsId:%s" % groupsId)
                logger.info(self.nepks)
                data = {
                    groupsId: [
                        self.nepks[0],
                        self.nepks[1]
                    ]
                }
                res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION, data)
                self.step.genInfo(res)

    def cancelBuildtunnel(self,tunnelGroMan="false"):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn off tunnel groups manager
        :return:
        """
        data = {
            "enable": tunnelGroMan
        }
        res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)
        self.step.genInfo(res)

    """
    def getRestMc(self,pri):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        chk_dt = filter(lambda x: x[0] == pri, rest_data)
        self.rest_mc = chk_dt[0][1]
    """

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

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Router to Dual bridge mode.")
        ip1 = self.wanIPs[0]
        ip2 = self.wanIPs[1]
        self.spsessions[0].execute(
            "system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s " % (ip1, self.tb_para['WANEM_DPIP1'], ip2, self.tb_para['WANEM2_DPIP1']))
        self.spsessions[0].execute("write memory")
        self.configTgNetwork()

    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        ifcfg_eth1_1_content_new = []
        ifcfg_eth1_1_content_new.append("TYPE=Ethernet")
        ifcfg_eth1_1_content_new.append("DEVICE=eth1:1")
        ifcfg_eth1_1_content_new.append("HWADDR=00:0c:29:25:72:7b")
        ifcfg_eth1_1_content_new.append("BOOTPROTO=static")
        ifcfg_eth1_1_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth1_1_content_new.append(("IPADDR=" + lab_credentials.get('ip_1326')))
        ifcfg_eth1_1_content_new.append("ONBOOT=yes")
        ifcfg_eth1_1_content_new.append("IPV6INIT=no")
        ifcfg_eth1_1_content_new.append(("GATEWAY=" + lab_credentials.get('ip_1325')))
        ifcfg_eth2_1_content_new = []
        ifcfg_eth2_1_content_new.append("TYPE=Ethernet")
        ifcfg_eth2_1_content_new.append("DEVICE=eth2:1")
        ifcfg_eth2_1_content_new.append("HWADDR=00:0c:29:25:72:85")
        ifcfg_eth2_1_content_new.append("BOOTPROTO=static")
        ifcfg_eth2_1_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth2_1_content_new.append(("IPADDR=" + lab_credentials.get('ip_1335')))
        ifcfg_eth2_1_content_new.append("ONBOOT=yes")
        ifcfg_eth2_1_content_new.append("IPV6INIT=no")
        ifcfg_eth2_1_content_new.append(("GATEWAY=" + lab_credentials.get('ip_1334')))
        self.tga['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth1_1_content_new), "1:1"))
        self.tga['tgsess'].execute("ifdown eth%s" % 1)
        self.tga['tgsess'].execute("ifup eth%s" % 1)
        self.tga['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth2_1_content_new), "2:1"))
        self.tga['tgsess'].execute("ifdown eth%s" % 2)
        self.tga['tgsess'].execute("ifup eth%s" % 2)

        response = self.tga['tgsess'].execute("ip route")
        self.step.genInfo(response)
        list(map(lambda x: self.tga['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0499') + " dev eth0"))
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1333') + "/32 via %s dev eth1:1") % self.wanIPs[0])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1340') + "/32 via %s dev eth2:1") % self.wanIPs[1])
        self.step.genInfo(self.tga['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        self.step.genInfo("Restore tg")
        self.tga['tgsess'].execute("rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%s" % '1:1')
        self.tga['tgsess'].execute("rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%s" % '2:1')
        response = self.tga['tgsess'].execute("ip route")
        list(map(lambda x: self.tga['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tga['tgsess'].execute("ifdown eth1")
        self.tga['tgsess'].execute("ifdown eth2")
        self.tga['tgsess'].execute("ifup eth1")
        self.tga['tgsess'].execute("ifup eth2")

        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1327') + " dev eth1"))
        self.tga['tgsess'].execute(("ip route del " + lab_credentials.get('ip_1333') + " via %s dev eth1") % self.wanIPs[0])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1331') + "/24 via %s dev eth1") % self.tb_para['ecva-lan0-ip'])
        self.tga['tgsess'].execute(("ip route del " + lab_credentials.get('ip_1340') + " via %s dev eth2") % self.wanIPs[1])
        self.tga['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1338') + "/24 via %s dev eth2") % self.tb_para['ecva-lan1-ip'])
        self.step.genInfo(self.tga['tgsess'].execute("ip route"))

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

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    def systemVxoaPathCharTemp(self):
        pass

    def verifyStateStep(self):
        if self.beyond8196:
            self.step.genStep("Send the traffic, verify pathchar state is Active")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
            self.step.genStep("Verify pathchar after 1 min, pathchar state is Short Idle")
            self.__abortSendTrafficsByIperf()
            time.sleep(65)
            self.verifyPathcharState(self.spsessions[0], pathState="Short Idle")
            self.step.genStep("Send the traffic, verify pathchar state is Active")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
            self.step.genStep("Wait for 6 mins, verify pathchar state is Long Idle.")
            self.__abortSendTrafficsByIperf()
            time.sleep(360)
            self.verifyPathcharState(self.spsessions[0], pathState="Long Idle")
            self.step.genStep("Send the traffic, verify pathchar state is Active")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.step.genStep("Send the traffic, verify TX state is Send, RX state is Receive")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
            self.step.genStep("Verify pathchar after 1 min, TX state is Short Idle, RX state is Idle")
            self.__abortSendTrafficsByIperf()
            time.sleep(65)
            self.verifyPathchar(self.spsessions[0], txstate="Short Idle", rxstate="Idle")
            self.step.genStep("Send the traffic, verify TX state is Send, RX state is Receive")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
            self.step.genStep("Wait for 6 mins, verify TX state is Long Idle, RX state is Ilde.")
            self.__abortSendTrafficsByIperf()
            time.sleep(360)
            self.verifyPathchar(self.spsessions[0], txstate="Long Idle", rxstate="Idle")
            self.step.genStep("Send the traffic, verify TX state is Send, RX state is Receive")
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")

    def verifyVXOA46055(self):
        #VXOA-46055:After applying BIO the underlay tunnel state is stuck to short-idle
        self.step.genStep("Wait for 6 mins, verify TX state is Long Idle, RX state is Ilde.")
        self.__abortSendTrafficsByIperf()
        time.sleep(360)
        self.verifyPathchar(self.spsessions[0], txstate="Long Idle", rxstate="Idle")
        self.step.genStep("Send the traffic, verify TX state is Send, RX state is Receive")
        self.sendIperfTraffic()
        time.sleep(5)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        self.step.genStep("Verify pathchar after 1 min, TX state is Short Idle, RX state is Idle")
        self.__abortSendTrafficsByIperf()
        time.sleep(65)
        self.verifyPathchar(self.spsessions[0], txstate="Short Idle", rxstate="Idle")

    def delTunnelGroup(self):
        tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        for intf in tunnelGroup:
            groupsId = intf['id']
            self.step.genInfo("groupsId:%s" % groupsId)
            deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)

    def del_acl(self):
        self.step.genInfo("Fetching Acl's")
        url="acls/"
        output1 = applianceGetBySp(url,self.sps[0])
        output2 = applianceGetBySp(url, self.sps[1])
        self.step.genInfo(output1)
        self.step.genInfo(output2)
        if len(output1)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : "+key)
                applianceRestDeleteBySp(tail_url, self.sps[0])
        if len(output2)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : " + key)
                applianceRestDeleteBySp(tail_url, self.sps[1])


    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            rmWanemDelay(self.wanemsessions[0])
            #rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            #closeWanemCliSession(self.wanemsessions[1])
            self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.del_acl()
            #appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data, self.sps[0])
            #appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sps[1])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)