from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

class SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new overlay with a specific link bonding policy and apply it to appliances.
    2. Verify 1 overlay and 2 underlay tunnels are created and up - active.
    3. Configure loss to a proper value for eth1, eth2 on wanem.
    4. Send matched traffic from tga to tgb.
    5. Verify traffic is expected
    6. Restore loss to 0 on wanem.
    author: ytan
    """
    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None

    # Overload the 'init' method to initialize variable
    def init(self):
        self.loss = None
        self.traffic_bw = None

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        pass

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.wanemsessions = []
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.flow_test = {}
        self.ol_id = None
        self.ol = None
        self.isBoost = False
        self.max_bw = 50000
        self.expect_lost_ratio = 0.0
        self.acl_name = "sdwan_acl"
        self.port = self.drive_data['port']
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.restoreLabels()
        self.init()

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)

        self.step.genStep('Configure interface labels')
        self.restoreInterfaces(self.spsessions, self.sps)

        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("Add acl on both appliances.")

        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        if sp_version == '8.0':
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list sdwan_acl 10 permit protocol ip any-ipv4 any-ipv4")
        else:
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Configure lables for interfaces in Deployment page on both appliances.")
        self.gmsrest.pushLabels()

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 3,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture(self):
        self.add_Apply_Overlay()

        self.setBandwidth()
        self.before()
        for i, wanemsess in enumerate(self.wanemsessions):
            # self.loss[i][0]:
            # eth1: 35000 35000 0 5
            # self.loss[i][1]:
            # eth2: 35000 35000 0 5
            self.__cfgWanDelayLoss(wanemsess, self.loss[i][0], self.loss[i][1])

        list(map(lambda x: x.execute("system network-memory erase"), self.spsessions))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.send_Verify_Traffic_Ping(self.tgs[1], self.tgs[0])

        self.after()

    def setBandwidth(self):
        for i, spsession in enumerate(self.spsessions):
            spsession.execute("shaper inbound wan disable")
            spsession.execute("shaper inbound wan traffic-class 1 excess-weight 100")
            spsession.execute("system bandwidth wan0 max %d" % self.max_bw)
            spsession.execute("shaper outbound  wan max-bandwidth %d" % self.max_bw)

            script = self.sps[i]['init_script']
            lines = script.splitlines()
            for line in lines:
                line = line.strip('\r')
                #system router rtr4 ip <redacted-ip> outbound-max-bw 2000
                if 'system router' in line and 'outbound-max-bw' in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw)
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    spsession.execute(' '.join(command_Array))

            spsession.execute("wr m")

    def __cfgWanDelayLoss(self, wanemsession, eth1_cfg, eth2_cfg):
        """
        wanemsession: cli session to wanem
        eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
        """

        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        # old: labtools:/export/home/sqa/tools
        # new: sponges1:/sqa/tools
        mod_filename = ''
        if version =="28" or version == "32":
            mod_filename = 'kwanem.ko'
        else:
            mod_filename = 'kwanem.FC%s.ko' % version

        config_string = ""

        if eth1_cfg == "" and eth2_cfg == "":
            wanemsession.execute('rmmod kwanem')
            return

        if eth1_cfg == "" and eth2_cfg != "" :
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string = 'echo -ne "eth2 %s\n" > config' % eth2_cfg

        if eth1_cfg != "":
            logging.info("Need to config eth1: %s" % eth1_cfg)
            config_string = 'echo -ne "eth1 %s' % eth1_cfg

        if eth1_cfg != "" and eth2_cfg == "":
            config_string += '\n" > config'

        if eth2_cfg != "" and eth1_cfg != "":
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string += '\neth2 %s\n" > config' % eth2_cfg

        cmds = ['mkdir /tools', 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
            'cp /tools/lib/%s /root' % mod_filename, 'cd /root', 'insmod %s' % mod_filename,
            config_string, 'cat config > /proc/kwanem/config',
            'umount /tools', 'rm -rf /tools config %s' % mod_filename, 'cat /proc/kwanem/config_adapters']

        for cmd in cmds:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)


    def send_Verify_Traffic_Ping(self, server_tg, client_tg):
        self.step.genStep('Send ping traffic from TG1 to TG2.')
        for i in range(10):
            pingAbort(client_tg)

            result = client_tg['tgsess'].execute_async("ping %s  -c 10000 -f -s 1400" % self.tb_para["tgb1-eth1"])
            while True:
                result = client_tg['tgsess'].execute_completed()
                if result: break;
                time.sleep(1)
            # self.step.genInfo(result)

            self.step.genStep('Parse flow logs.')
            result_dict = self.__parsePingFlowLogs(result)
            self.step.genInfo(str(result_dict))
            if float(result_dict['lost_ratio']) > self.expect_lost_ratio:
                self.step.genInfo("Try again")
            else:
                pingAbort(client_tg)
                return
            pingAbort(client_tg)
        assert_true(False, "Try 10 times and failed.")

    def __parsePingFlowLogs(self, output):
        result = {}
        logs_lines = output.splitlines()
        for i, log_line in enumerate(logs_lines):
            if "packet loss" in log_line:
                #10000 packets transmitted, 10000 received, 0% packet loss, time 19206ms
                #10000 10000 0 19206
                number_array = re.findall("[-+]?\d+[\.]?\d*[eE]?[-+]?\d*", log_line)
                result['total_packet'] = number_array[0]
                result['lost_ratio'] = number_array[2]
                break
        return result


    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            for wanemsess in self.wanemsessions:
                wanemsess.execute('rmmod kwanem')

            if len(self.tgs) > 0:
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
