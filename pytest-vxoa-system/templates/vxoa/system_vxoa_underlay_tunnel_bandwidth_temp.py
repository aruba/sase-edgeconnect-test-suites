import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

class SystemVxoaUnderlayTunnelBandwidth(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Configure outbound and inbound BW.
    2. Verify BW configuration ok
    3. Create tunnel on wan0/wan1 interface
    4. Send matched traffic from tga(tgb) to tgb(tga).
    5. Verify traffic is expected
    author: ytan
    """
    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        self.disableDRC()
        self.enableShaper()

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_name = ['autoul-vxa', 'autoul-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.wanemsessions = []
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1 # unit: Mbits
        self.max_bw_configurations = [[5000, 6000, 7000,8000], [1000, 2000, 3000,4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.step.genInfo("self.max_bw_configurations: %s" % str(self.max_bw_configurations))
        self.duration = 1 #minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[(lab_credentials.get('ip_1077')), (lab_credentials.get('ip_1080'))], [(lab_credentials.get('ip_1081')), (lab_credentials.get('ip_1083'))]]
        self.tunnel_mode = "udp"
        self.tunnel_names = []
        self.port = self.drive_data['port']
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.spsessions[0].execute("system auto-syn enable")
        self.spsessions[1].execute("system auto-syn enable")
        self.init()

    def enableShaper(self):
        for spsession in self.spsessions:
            spsession.execute("shaper inbound wan enable")

    def disableShaper(self):
        for spsession in self.spsessions:
            spsession.execute("shaper inbound wan disable")

    def enableDRC(self):
        for spsession in self.spsessions:
            spsession.execute("system bandwidth if-rx-target enable")
            spsession.execute("system bandwidth wan0 rx-target %d" % self.sys_max_bw)

    def disableDRC(self):
        for spsession in self.spsessions:
            spsession.execute("system bandwidth if-rx-target disable")
            spsession.execute("system bandwidth wan0 rx-target 0")

    def systemVxoaUnderlayTunnelBandwidth(self):
        self.before()

        self.setBandwidth()

        if len(self.tunnel_ip_pairs) > 0:
            self.createTunnels(self.spsessions, self.tunnel_ip_pairs, self.tunnel_mode)

        time.sleep(20)

        self.verifyBandwidth()

        for i, wanemsess in enumerate(self.wanemsessions):
            # self.loss[i][0]:
            # eth1: 35000 35000 0 5
            # self.loss[i][1]:
            # eth2: 35000 35000 0 5
            self.__cfgWanDelayLoss(wanemsess, self.loss[i][0], self.loss[i][1])

        if len(self.tgs) > 0:
            #server_tg, client_tg
            if self.use_tunnel == 1:
                for i, sess in enumerate(self.spsessions):
                    sess.execute("interface tunnel %s admin down" % self.tunnel_names[i][1])
            else:
                for i, sess in enumerate(self.spsessions):
                    sess.execute("interface tunnel %s admin down" % self.tunnel_names[i][0])
            self.sendVerifyTraffic(self.tgs[0], self.tgs[1])

        self.after()

    def setBandwidth(self):
        mode = getSystemMode(self.spsessions[0])
        for i, spsession in enumerate(self.spsessions):
            if "bridge" in mode:
                pass
            elif "inline" in mode:
                spsession.execute("shaper inbound wan max-bandwidth %d" % self.sys_max_bw )
                spsession.execute("shaper inbound wan traffic-class 1 excess-weight 100")
                spsession.execute("system bandwidth wan0 max %d" % self.sys_max_bw )
                spsession.execute("shaper outbound  wan max-bandwidth %d" % self.sys_max_bw )

                script = self.sps[i]['init_script']
                lines = script.splitlines()
                for line in lines:
                    line = line.strip('\r')
                    #system router rtr4 ip <redacted-ip> outbound-max-bw 2000
                    if 'system router' in line and 'outbound-max-bw' in line and "rtr3" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][0])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system router' in line and 'inbound-max-bw' in line and "rtr3" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][1])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system router' in line and 'outbound-max-bw' in line and "rtr4" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][2])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system router' in line and 'inbound-max-bw' in line and "rtr4" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][3])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

            spsession.execute("wr m")

    def verifyBandwidth(self):
        output = self.spsessions[0].execute("sh tunnel %s configured" % self.tunnel_names[0][0])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[2].strip())
        #max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000,4000]]
        #    [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st out bw, sp2_1st in bw, sp2_2nd out bw, sp2_2nd in bw]
        self.step.genInfo("BW of tunnel %s: %d, Interface configured BW(spa wan0 out): %d, BW(spb wan0 in): %d" % (self.tunnel_names[0][0], display_bw, self.max_bw_configurations[0][0], self.max_bw_configurations[1][1]))
        assert_true(display_bw == min(self.max_bw_configurations[0][0], self.max_bw_configurations[1][1], self.sys_max_bw))

        output = self.spsessions[0].execute("sh tunnel %s configured" % self.tunnel_names[0][1])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[2].strip())
        self.step.genInfo("BW of tunnel %s: %d, Interface configured BW(spa wan1 out): %d, BW(spb wan1 in): %d" % (self.tunnel_names[0][1], display_bw, self.max_bw_configurations[0][2], self.max_bw_configurations[1][3]))
        assert_true(display_bw == min(self.max_bw_configurations[0][2], self.max_bw_configurations[1][3], self.sys_max_bw))

        output = self.spsessions[1].execute("sh tunnel %s configured" % self.tunnel_names[1][0])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[2].strip())
        self.step.genInfo("BW of tunnel %s: %d, Interface configured BW(spb wan0 out): %d, BW(spa wan0 in): %d" % (self.tunnel_names[1][0], display_bw, self.max_bw_configurations[1][0], self.max_bw_configurations[0][1]))
        assert_true(display_bw == min(self.max_bw_configurations[1][0], self.max_bw_configurations[0][1], self.sys_max_bw))

        output = self.spsessions[1].execute("sh tunnel %s configured" % self.tunnel_names[1][1])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[2].strip())
        self.step.genInfo("BW of tunnel %s: %d, Interface configured BW(spb wan1 out): %d, BW(spa wan1 in): %d" % (self.tunnel_names[1][1], display_bw, self.max_bw_configurations[1][2], self.max_bw_configurations[0][3]))
        assert_true(display_bw == min(self.max_bw_configurations[1][2], self.max_bw_configurations[0][3], self.sys_max_bw))

    def createTunnels(self, spsessions, ip_pairs, mode):
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions, wait_time=15)
        self.step.genStep("Use CLI to create tunnels using the interfaces.")
        int_pairs = ip_pairs
        for i, sess in enumerate(spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            names = []
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip.replace(".", "_"), remote_ip.replace(".", "_"))
                names.append(tunnel_name)
                if mode == "ipsec" or mode == "gre":
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_name, local_ip, remote_ip))
                else:
                    sess.execute("interface tunnel %s create %s %s 32 auto %s" % (tunnel_name, local_ip, remote_ip, mode))
                if mode == "ipsec":
                    sess.execute(("interface tunnel %s ipsec preshared-key ecorg-" + lab_credentials.get('ip_0766') + "-" + lab_credentials.get('ip_0769')) % tunnel_name)
                    sess.execute("interface tunnel %s ipsec enable" % (tunnel_name))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            self.tunnel_names.append(names)


    def __cfgWanDelayLoss(self, wanemsession, eth1_cfg, eth2_cfg):
        """
        wanemsession: cli session to wanem
        eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
        """

        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        # old: labtools:/export/home/sqa/tools
        # new: sponges1:/sqa/tools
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
                'cp /tools/lib/kwanem.FC%s.ko /root' % version, 'cd /root', 'insmod kwanem.FC%s.ko' % version,
                config_string, 'cat config > /proc/kwanem/config',
                'umount /tools', 'rm -rf /tools config kwanem.FC%s.ko' % version, 'cat /proc/kwanem/config_adapters']
        for cmd in cmds:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)


    def sendVerifyTraffic(self, server_tg, client_tg):
        self.step.genStep('Send udp traffic from TG1 to TG2 through ports %s.' % self.port)

        fName = "nohup_%s.out" % self.port[0]
        server_tg['tgsess'].execute('nohup tcpperf -s %s > %s &' % (self.port[0], fName))
        time.sleep(5)
        client_tg['tgsess'].execute('nohup tcpperf -c %s %s -r %d -e 1000000000000 > %s &' %(server_tg['datapath_ip'], self.port[0], self.max_bw * 1000000000, fName))

        self.step.genStep('Wait for %d seconds.'%(self.duration*60 +20))
        time.sleep(self.duration*60 +20)

        self.verifyTunnelTraffic("tx", self.traffic_verify["tx"], [self.port])
        self.verifyTunnelTraffic("rx", self.traffic_verify["rx"], [self.port])

        abortSendTrafficsByTcpPerf(server_tg, client_tg)

    def __getFlowTraffic(self, spsession, ports):
        spsession.execute("no cli session paging enable")
        output = spsession.execute("show active-flows")

        lines = output.split("\r\n")
        lines = [x for x in lines if "show active-flows" not in x]
        lines_count = len(lines)

        current = 2  # the first flows data line
        flows = {}
        while current < lines_count:
            flow_data = []
            if len(lines[current].split()[6]) <= 22:
                data_lens = [len(x) for x in lines[current - 1].split()]
                pos = 0
                for data_len in data_lens:
                    flow_data.append(lines[current][pos:data_len + pos].strip())
                    pos = pos + data_len + 1
            else:
                flow_data = lines[current].split()

            protocol = lines[current + 2].split(":")
            wan_rx_bytes = lines[current + 3].split(":")[2]
            wan_tx_bytes = lines[current + 4].split(":")[2]
            if str(flow_data[3]) in ports[0] and flow_data[6].lower() not in ["error", "deleted", "none"] :
                flows["rx"] = int(wan_rx_bytes.strip())
                flows["tx"] = int(wan_tx_bytes.strip())
                if compareApplianceVersion(spsession, (lab_credentials.get('ip_0402'))):
                    if len(flow_data) == 14:
                        flows["up_time"] = flow_data[12] + flow_data[13]
                    elif len(flow_data) == 13:
                        flows["up_time"] = flow_data[11] + flow_data[12]
                    else:
                        flows["up_time"] = flow_data[12]
                elif len(flow_data) == 15:
                    flows["up_time"] = flow_data[13] + flow_data[14]
                else:
                    flows["up_time"] = flow_data[13]
                return flows
            current += 9


    def verifyTunnelTraffic(self, type, spsession, ports):
        self.step.genStep("Verify traffic rate is expected.")
        inst_traffic = self.__getFlowTraffic(spsession, ports)
        #re.findall(r'[-+]?\d+[\.]?\d*[eE]?[-+]?\d*', '1m 8.011s')
        #['1', '8.011']
        uptime_m_s = re.findall(r'[-+]?\d+[\.]?\d*[eE]?[-+]?\d*', inst_traffic["up_time"])
        uptime = int(uptime_m_s[0]) * 60 + float(uptime_m_s[1])
        self.step.genInfo("Traffic rate first time: %f, Configured speed: %f, Wait for 1 minute." % (inst_traffic[type] * 8 / uptime, self.max_bw * 1000000))
        assert_true( (inst_traffic[type] * 8 / uptime ) / (self.max_bw * 1000000)> (1 - self.deviation) )
        time.sleep(60)
        inst_traffic = self.__getFlowTraffic(spsession, ports)
        uptime_m_s = re.findall(r'[-+]?\d+[\.]?\d*[eE]?[-+]?\d*', inst_traffic["up_time"])
        uptime = int(uptime_m_s[0]) * 60 + float(uptime_m_s[1])
        self.step.genInfo("Traffic rate second time: %f, Configured speed: %f." % (inst_traffic[type] * 8 / uptime, self.max_bw * 1000000))
        assert_true( (inst_traffic[type] * 8 / uptime ) / (self.max_bw * 1000000) > (1 - self.deviation) )

    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            for wanemsess in self.wanemsessions:
                wanemsess.execute('rmmod kwanem')

            if len(self.tgs) > 0:
                abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
