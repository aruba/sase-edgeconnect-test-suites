import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_auto,
    pytest.mark.historical_wan_interfaces_stats_bridge,
    pytest.mark.TestServerToBridgeBytesTXPingOpt,
    pytest.mark.skip()
]
class TestServerToBridgeBytesTXPingOpt(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28286: Verify Interface stats with port flexibility
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "c"

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.tgs = [None, None]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command
        self.duration = 30  # 58 seconds
        self.tunnel_names = []
        self.deviation = 0.40
        self.tunnel_mode = "udp"

        self.interface_name = "wan0"  # wan0, wan1, lan0, lan1 ...

        self.protocol_type = "ping"  # ping, tcp, udp

        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"

        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"

        self.port = self.drive_data['port']
        self.skip_errors = True
        self.init()

    def init(self):
        self.tgs = createSpecificTgInfos(["auto-tgj", "auto-tgc"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "udp"
        self.interface_name = "wan0"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"
        self.tunnel_ip_pairs = [[self.tb_para["SP1_APPIP"], self.tb_para["SP7_APPIP"]]]
        self.server_ip = self.tb_para["TG3_DPIP"]

    def before(self):
        self.__switchMode()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        # self.spsessions_shell.close()
        time.sleep(10)
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command

    def send_Verify_Traffic(self, server_tg, client_tg):
        self.step.genStep('Remove all old stats files.')
        applianceCliToShell(self.spsessions_shell)
        self.spsessions_shell.execute("rm -rf /var/opt/tms/stats2/st2-*")

        self.step.genStep("Waiting for a new file generated and remove it to start our testing")
        output = self.spsessions_shell.execute("ls /var/opt/tms/stats2")
        while True:
            if "st2-" in output:
                self.spsessions_shell.execute("rm -rf /var/opt/tms/stats2/st2-*")
                break
            else:
                time.sleep(1)
                output = self.spsessions_shell.execute("ls /var/opt/tms/stats2")

        self.step.genStep("Start to run command: monitor %s" % self.interface_name)
        self.spsessions[0].sendline("monitor %s\r" % self.interface_name)

        self.step.genStep('Send %s traffic from TG1 to TG2' % (self.protocol_type))
        if self.protocol_type == 'tcp' or self.protocol_type == 'udp':
            # sendTrafficsOnPortsByIperf(server_tg, client_tg, self.port, protocol=self.protocol_type, bw='1M', duration=self.duration/60)
            if self.protocol_type == 'udp':
                server_tg['tgsess'].execute("nohup iperf -s -p %s -u &" % self.port[0])
                client_tg['tgsess'].execute(
                    "nohup iperf -c %s -p %s -t %d  -u -d &" % (self.server_ip, self.port[0], self.duration))
            else:
                server_tg['tgsess'].execute("nohup iperf -s -p %s &" % self.port[0])
                client_tg['tgsess'].execute(
                    "nohup iperf -c %s -p %s -t %d -d &" % (self.server_ip, self.port[0], self.duration))
        elif self.protocol_type == 'icmp':
            self.step.genInfo("Run command: nohup ping -s 1500 %s > /tmp/ping.log &" % self.server_ip)
            client_tg['tgsess'].execute("nohup ping -s 1500 %s > /tmp/ping.log &" % self.server_ip)

        # Need to sleep more time than send traffic duration to make sure flow is done before we parse flow logs
        self.step.genStep('Traffic running for %d seconds.' % (self.duration))
        time.sleep(self.duration)

        self.step.genInfo("Got monitor output.")
        self.spsessions[0].sendcontrol('c')
        # output_monitor = self.spsessions[0].sendline("^C")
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
        # self.step.genInfo(output_monitor)
        result_dict_monitor = self.parseMonitorOutput(output_monitor)
        self.step.genInfo(str(result_dict_monitor))
        self.step.genInfo("=======================================================")

        self.step.genInfo("Check files.")
        ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/")
        loop = 0
        file_nums = re.findall(r'st2-[0-9]+.tgz', ls_output)
        # check if file generated, wait until file exists
        while len(file_nums) < 1 and loop < 100:
            time.sleep(1)
            loop += 1
            ls_output = self.spsessions_shell.execute("ls /var/opt/tms/stats2/")
            file_nums = re.findall(r'st2-[0-9]+.tgz', ls_output)

        dirs = ls_output.split()
        result_dict_file = {'bytes_tx': 0, 'bytes_rx': 0, 'pkts_tx': 0, 'pkts_rx': 0, "ohead_bytes_rx": 0,
                            "ohead_bytes_tx": 0}
        for file_dir in dirs:
            if file_dir.endswith(".tgz"):
                self.spsessions_shell.execute("cd /var/opt/tms/stats2/")
                self.spsessions_shell.execute("tar zxvf /var/opt/tms/stats2/%s" % file_dir)
                if not file_dir.split(".")[0] in dirs:
                    dirs.append(file_dir.split(".")[0])
                    break

        for file_dir in dirs:
            if not file_dir.endswith(".tgz") and file_dir.startswith("st2-"):
                output = self.spsessions_shell.execute("cat /var/opt/tms/stats2/%s/interface.csv" % file_dir)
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
            self.step.genInfo(
                "File data div monitor data is %f, should be less than %f" % (percent_data, self.deviation))
            assert_true(percent_data < self.deviation)

        if self.verify_field in ['ohead_bytes_rx', 'ohead_bytes_tx']:
            self.step.genInfo(
                "Assert %s is over 0: Actual value is: %d" % (self.verify_field, result_dict_file[self.verify_field]))
            assert_true(result_dict_file[self.verify_field] > 0)
            #
            # assert_true(float(result['lost_ratio']) <= self.expect_lost_ratio)
            #
            # if self.protocol_type == 'tcp' or self.protocol_type == 'udp':
            #     abortSendTrafficsByIperf(server_tg, client_tg)
            # elif self.protocol_type == 'ping':
            #     pingAbort(client_tg)


    def __switchMode(self):
        self.step.genStep("Switch appliance from Server to Bridge mode.")
        ip = self.tunnel_ip_pairs[0][0]
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("write memory")
        self.__reboot()
        """
        Please note that depending on the speed of your cli connection and the complexity of the tunneld configuration, you may need to wait until tunneld has moved to running - Ready -
 
        show pm process tunneld
        Process tunneld
           Launchable:      yes
           Auto-launch:     yes
           Auto-relaunch:   yes
           Path:            /opt/tms/bin/tunneld
           Current status:  running - Ready
           PID:             2022
           Num. failures:   0
           Last terminated:
           Uptime:          2d 3h 25m 33.260s
           Max snapshots:   2
           Test liveness:   yes
           Init count:      20
           Hung count:      4
        """
        for i in range(10):
            output = self.spsessions[0].execute("show pm process tunneld")
            if "running - Ready" in output:
                self.step.genInfo("tunneld process is ready.")
                break
            else:
                self.step.genInfo("Waiting for tunneld process is ready.")
                time.sleep(10)


    def after(self):
        self.step.genStep("Switch appliance back to Server mode.")
        cmds = filter(lambda x: 'system mode server' in x, self.sps[0]['init_script'].split('\r\n'))
        self.spsessions[0].execute("no system mode")
        for cmd in cmds:
            self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("write memory")
        self.__reboot()

    def __reboot(self):
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(50)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def tearDown_Case(self):
        mode = getSystemMode(self.spsessions[0])
        if "server" not in mode:
            self.after()

    def test_ServerToBridgeBytesTXPingOpt(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()


