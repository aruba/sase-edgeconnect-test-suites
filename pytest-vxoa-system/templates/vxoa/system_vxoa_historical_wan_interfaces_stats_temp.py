import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

class SystemVxoaHistoricalWanInterfacesStatsTemp(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Basic configuration
    2. Remove all stats files if yes
    3. Run traffic
    4. Verify traffic is correct
    author: ytan
    """
    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        pass

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.tunnel_ip_pairs = [[self.tb_para["vxa-wan0-ip"], self.tb_para["vxb-wan0-ip"]], [self.tb_para["vxa-wan1-ip"], self.tb_para["vxb-wan1-ip"]]]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.spsessions_shell = ApplianceSession(self.sps[0]) # this is for shell command
        self.duration = 30 #58 seconds
        self.tunnel_names = []
        self.deviation = 0.35
        self.server_ip = self.tb_para["tgb1-eth1"]
        self.tunnel_mode = "udp"

        if self.tb_para['testbed_type'] == "hardware":
            self.interface_name = "twan0"  # wan0, wan1, lan0, lan1 ...
        elif self.tb_para['testbed_type'] == "virtual":
            self.interface_name = "wan0"  # wan0, wan1, lan0, lan1 ...

        self.protocol_type = "ping" # ping, tcp, udp

        #optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"

        #bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"

        self.port = self.drive_data['port']
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.init()

    def systemVxoaHistoricalWanInterfacesStatsTemp(self):
        self.before()
        if self.protocol_type == "ping":
            self.protocol_type = "icmp"


        if len(self.tunnel_ip_pairs) > 0:
            self.createTunnels(self.spsessions, self.tunnel_ip_pairs, self.tunnel_mode)

        self.setRoutePolicy()

        self.send_Verify_Traffic(self.tgs[1], self.tgs[0])
        self.after()

    def setRoutePolicy(self):
        for i in range(2):
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute("no route-map map1 10")
            if self.protocol_type == "icmp":
                self.spsessions[i].execute("route-map map1 10 match matchstr protocol:%s" % self.protocol_type)
            else:
                self.spsessions[i].execute("route-map map1 10 match matchstr protocol:%s,either_port:%s" % (self.protocol_type, self.port[0]))

        if self.traffic_type == "optimized":
            if self.interface_name in ["wan0", "twan0","lan0","tlan0"]:
                self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnel_names[0][0])
                self.spsessions[0].execute("wr m")
                self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnel_names[1][0])
                self.spsessions[1].execute("wr m")

            if self.interface_name in ["wan1","twan1", "lan1","tlan1"]:
                self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnel_names[0][1])
                self.spsessions[0].execute("wr m")
                self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnel_names[1][1])
                self.spsessions[1].execute("wr m")
        elif self.traffic_type == "pass-through":
            self.spsessions[0].execute("route-map map1 10 set pass-through shaped")
            self.spsessions[0].execute("wr m")
            self.spsessions[1].execute("route-map map1 10 set pass-through shaped")
            self.spsessions[1].execute("wr m")
        elif self.traffic_type == "pass-through-unshaped":
            self.spsessions[0].execute("route-map map1 10 set pass-through unshaped")
            self.spsessions[0].execute("wr m")
            self.spsessions[1].execute("route-map map1 10 set pass-through unshaped")
            self.spsessions[1].execute("wr m")


    def send_Verify_Traffic(self, server_tg, client_tg):
        self.step.genStep('Remove all old stats files.')
        applianceCliToShell(self.spsessions_shell)
        self.spsessions_shell.execute("rm -rf /var/opt/tms/stats2/st2-*")

        self.step.genStep("Waiting for a new file generated and remove it to start our testing")
        # output = self.spsessions_shell.execute("ls /var/opt/tms/stats2")
        output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/st2-*")
        # Limit the loop to 100 iterations max
        max_iterations = 100
        loop_count = 0
        while loop_count < max_iterations:
            self.step.genInfo("Loop %s: Check if stats file generated." % (loop_count + 1))
            if "st2-" in output:
                self.spsessions_shell.execute("rm -rf /var/opt/tms/stats2/st2-*")
                break
            else:
                time.sleep(1)
                # output = self.spsessions_shell.execute("ls /var/opt/tms/stats2")
                output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/st2-*")
                loop_count += 1

        self.step.genStep("Start to run command: monitor %s" % self.interface_name)
        self.spsessions[0].sendline("monitor %s\r" % self.interface_name)

        self.step.genStep('Send %s traffic from TG1 to TG2' % (self.protocol_type))
        if self.protocol_type == 'tcp' or self.protocol_type == 'udp':
            #sendTrafficsOnPortsByIperf(server_tg, client_tg, self.port, protocol=self.protocol_type, bw='1M', duration=self.duration/60)
            if self.protocol_type == 'udp':
                server_tg['tgsess'].execute("nohup iperf -s -p %s -u &" % self.port[0])
                client_tg['tgsess'].execute("nohup iperf -c %s -p %s -t %d  -u -d &" % (self.server_ip, self.port[0], self.duration))
            else:
                server_tg['tgsess'].execute("nohup iperf -s -p %s &" % self.port[0])
                client_tg['tgsess'].execute("nohup iperf -c %s -p %s -t %d -d &" % (self.server_ip, self.port[0], self.duration))
        elif self.protocol_type == 'icmp':
            self.step.genInfo("Run command: nohup ping -s 1500 %s > /tmp/ping.log &" % self.server_ip)
            client_tg['tgsess'].execute("nohup ping -s 1500 %s > /tmp/ping.log &" % self.server_ip)

        # Need to sleep more time than send traffic duration to make sure flow is done before we parse flow logs
        self.step.genStep('Traffic running for %d seconds.'%(self.duration))
        time.sleep(self.duration)


        self.step.genInfo("Got monitor output.")
        self.spsessions[0].sendcontrol('c')
        #output_monitor = self.spsessions[0].sendline("^C")
        output_monitor = self.spsessions[0].execute("")

        expect_data = 0
        if self.protocol_type == 'icmp':
            self.step.genInfo("Kill ping process.")
            client_tg['tgsess'].execute("killall ping")
            time.sleep(10)
            output = client_tg['tgsess'].execute("wc /tmp/ping.log")
            self.step.genInfo(output)
            expect_data = int(output.split()[0]) - 1
            self.step.genInfo("There are %d 1500 bytes length packets sent." % expect_data)
        else:
            abortSendTrafficsByIperf(server_tg, client_tg)

        self.step.genInfo("====================Monitor Total======================")
        #self.step.genInfo(output_monitor)
        result_dict_monitor = self.parseMonitorOutput(output_monitor)
        self.step.genInfo(str(result_dict_monitor))
        self.step.genInfo("=======================================================")

        self.step.genInfo("Check files.")
        #ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/")
        ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/st2-*")
        loop = 0
        file_nums = re.findall(r'st2-[0-9]+.tgz', ls_output)
        #check if file generated, wait until file exists
        while len(file_nums) < 2 and loop < 100:
            time.sleep(1)
            loop += 1
            # ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/")
            ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/st2-*")
            file_nums = re.findall(r'st2-[0-9]+.tgz', ls_output)

        dirs = ls_output.split()
        result_dict_file = {'bytes_tx': 0, 'bytes_rx': 0, 'pkts_tx': 0, 'pkts_rx': 0, "ohead_bytes_rx": 0, "ohead_bytes_tx": 0}
        for file_dir in dirs:
            if file_dir.endswith(".tgz"):
                self.spsessions_shell.execute("cd /var/opt/tms/stats2/")
                # self.spsessions_shell.execute("tar zxvf /var/opt/tms/stats2/%s" % file_dir)
                self.spsessions_shell.execute("tar zxvf %s" % file_dir)

        # ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/")
        ls_output = self.spsessions_shell.execute("ls -d */")
        dirs = ls_output.split()
        for file_dir in dirs:
            if not file_dir.endswith(".tgz") and file_dir.startswith("st2-"):
                # output = self.spsessions_shell.execute("cat /var/opt/tms/stats2/%s/interface.csv" % file_dir)
                output = self.spsessions_shell.execute("cat %s/interface.csv" % file_dir)
                self.step.genInfo("---------------------------------------------\r\n")
                self.step.genStep('Parse stats2 file logs.')
                result_temp = self.parseStatsFile(output)
                for i in range(len(result_temp)):
                    self.step.genInfo(str(result_temp[i]))
                    if self.traffic_type in result_temp[i][1]:
                        result_dict_file['bytes_tx'] += int(result_temp[i][2])
                        result_dict_file['bytes_rx'] += int(result_temp[i][3])
                        result_dict_file['pkts_tx'] += int(result_temp[i][4])
                        result_dict_file['pkts_rx'] += int(result_temp[i][5])
                        result_dict_file['ohead_bytes_rx'] += int(result_temp[i][7])
                        result_dict_file['ohead_bytes_tx'] += int(result_temp[i][6])

        self.step.genInfo(str(result_dict_file))
        if self.verify_field in ['bytes_tx', 'bytes_rx', 'pkts_tx', 'pkts_rx']:
            percent_data = abs(1 - result_dict_file[self.verify_field] / float(result_dict_monitor[self.verify_field]))
            self.step.genInfo("File data div monitor data is %f, should be less than %f" % (percent_data, self.deviation))
            assert_true(percent_data < self.deviation)

        if self.verify_field in ['ohead_bytes_rx', 'ohead_bytes_tx']:
            self.step.genInfo("Assert %s is over 0: Actual value is: %d" % (self.verify_field, result_dict_file[self.verify_field]))
            assert_true(result_dict_file[self.verify_field] > 0)
        #
        # assert_true(float(result['lost_ratio']) <= self.expect_lost_ratio)
        #
        # if self.protocol_type == 'tcp' or self.protocol_type == 'udp':
        #     abortSendTrafficsByIperf(server_tg, client_tg)
        # elif self.protocol_type == 'ping':
        #     pingAbort(client_tg)

    def parseStatsFile(self, output):
        """
        output:
        ifname,traftype,bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        wan0,optimized traffic,42056,0,120,0,42056,0,120,0,0,0,0,0
        wan0,pass-through,136,0,2,0,0,0,0,0,0,0,0,0
        wan0,pass-through-unshaped,52,0,1,0,0,0,0,0,0,0,0,0
        wan0,all traffic,42244,0,123,0,42056,0,120,0,0,0,0,0
        wan1,optimized traffic,795,0,3,0,795,0,3,0,0,0,0,0
        wan1,pass-through,136,0,2,0,0,0,0,0,0,0,0,0
        wan1,pass-through-unshaped,52,0,1,0,0,0,0,0,0,0,0,0
        wan1,all traffic,983,0,6,0,795,0,3,0,0,0,0,0
        bvi0,optimized traffic,0,42056,0,120,0,42056,0,120,0,0,0,0
        bvi0,all traffic,0,42056,0,120,0,42056,0,120,0,0,0,0
        bvi1,optimized traffic,0,837,0,3,0,837,0,3,0,0,0,0
        bvi1,all traffic,0,837,0,3,0,837,0,3,0,0,0,0

        return:
        [[field_lists],
        [wan lists]]
        """
        result_list = []
        field_names = []
        file_lines = output.splitlines()

        assert_true(len(file_lines) >= 1)
        if file_lines[0].startswith("cat"):
            field_names = file_lines[1].split(",")
        else:
            field_names = file_lines[0].split(",")
        result_list.append(field_names)
        for i, monitor_line in enumerate(file_lines):
            if monitor_line.startswith(self.interface_name):
                result_list.append(monitor_line.split(","))
        return result_list

    def parseMonitorOutput(self, output):
        """
        output:
        INFO:root: monitor wan0
wan0  (intrvl) Rx           Tx     (avg) Rx           Tx  (intrvl) RxPkts       TxPkts (avg) RxPkts       Txpkts
-----------------------------------------------------------------------------------------------------------------

                3            3            3            3                1            1            1            1
                8            8            6            6                3            3            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                4            4            6            6                2            2            2            2
                6            6            6            6                2            2            2            2
                8            8            6            6                3            3            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
wan0  (intrvl) Rx           Tx     (avg) Rx           Tx  (intrvl) RxPkts       TxPkts (avg) RxPkts       Txpkts
-----------------------------------------------------------------------------------------------------------------
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                8            8            6            6                3            3            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                6            6            6            6                2            2            3            3
                7            6            6            6                3            3            3            3
                8            8            6            6                3            3            3            3


        return:
        {"rx_bytes": 3423, "tx_bytes": 324, "rx_pkts": 4, "tx_pkts": 4}
        """
        result_dict = {"bytes_rx": 0, "bytes_tx": 0, "pkts_rx": 0, "pkts_tx": 0}
        #Find all available lines
        monitor_lines = re.findall(r'([ 0-9]+)', output)

        assert_true(len(monitor_lines) >= 1)
        for monitor_line in monitor_lines:
            data = monitor_line.split()
            if len(data) >= 8:
                result_dict["bytes_rx"] += int(data[0]) * 1024 / 8
                result_dict["bytes_tx"] += int(data[1]) * 1024 / 8
                result_dict["pkts_rx"] += int(data[4])
                result_dict["pkts_tx"] += int(data[5])

        return result_dict

    def createTunnels(self, spsessions, ip_pairs, mode):
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions, wait_time=15)
        if self.traffic_type != "optimized":
            return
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
                time.sleep(10)
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            self.tunnel_names.append(names)

        self.step.genStep("Verify tunnel(s) is up.")
        assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], self.tunnel_names[0][0], loops=20, interval=10))


    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            if len(self.tgs) > 0:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            #resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
