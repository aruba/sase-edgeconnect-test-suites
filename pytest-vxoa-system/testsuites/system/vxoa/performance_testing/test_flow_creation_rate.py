import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.performance_flow,
    pytest.mark.test_create_flow
]
class TestFlowCreationRate( FlowsHelpers, TestCase):
    """

    """
    def init(self):
        self.skip_errors = True
        # for i in range(2):
        #     self.spsessions[i].execute("reboot noconfirm")
        #     self.spsessions[i].close()
        self.tb_components = self.testbed.testbed['components']
        self.vmware_sess1 = session.Traffic_Generator({'mgmt_addr': self.tb_components['imix-esxia']['mgmt_addr'],
                                                       'login': self.tb_components['imix-esxia']['login'],
                                                       'password': self.tb_components['imix-esxia']['password']})
        self.vmware_sess2 = session.Traffic_Generator({'mgmt_addr': self.tb_components['imix-esxib']['mgmt_addr'],
                                                       'login': self.tb_components['imix-esxib']['login'],
                                                       'password': self.tb_components['imix-esxib']['password']})
        # self.restartChassis(vmware_sess=self.vmware_sess1, vm_host_name="imix_AVv_portA")
        # self.restartChassis(vmware_sess=self.vmware_sess2, vm_host_name="imix_AVv_portB")
        # #[root@localhost:~] vim-cmd vmsvc/getallvms | grep imix-win10_1
        # #17     imix-win10       [datastore1] imix-win10_1/imix-win10_1.vmx       windows9_64Guest       vmx-11
        # self.restartChassis(vmware_sess=self.vmware_sess1, vm_host_name="imix-win10_1")
        # time.sleep(20)
        # self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        deleteTunnel(self.spsessions)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.createOverlay()

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_name = ['ecva', 'ecvb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.testbed = GmsTestGlobals().getTestbed()
        self.init()

        self.wins = self.testbed.components(role='wincli')
        self.win_sessions = [WinSession(x) for x in self.wins]
        self.win_sessions[0].execute('cd Project_0001-Test_0002')
        # self.win_sessions[0].execute('cd Project_0001-Test_0003')
        self.win_sessions[0].execute('pwd')

    def test_FlowCreationRate(self):
        applianceCliToShell(self.spsessions[0])
        self.step.genInfo("Start monitor flow on appliance...")
        self.spsessions[0].execute("cd /var/home/root/")
#         monitor_sh = """while true; do
# NUMBER=$(tunbug 720| egrep 'Flow entry creation  '| grep -o -E '[0-9]+')
# sleep 1
# NUMBER2=$(tunbug 720| egrep 'Flow entry creation  '| grep -o -E '[0-9]+')
# count=$(echo "$NUMBER2 - $NUMBER"|bc)
# echo $count
# done"""
#         self.spsessions[0].execute('echo "%s" > flow.sh' % monitor_sh)
#         self.spsessions[0].execute("chmod +x flow.sh")
        output = self.spsessions[0].execute("nohup ./flow.sh > /tmp/flows.log &")
        pid = output.splitlines()[0].split()[1]
        self.step.genInfo("pid: %s" % pid)

        output = self.win_sessions[0].execute('tclsh.exe ./test.tcl', timeout=100)
        self.step.genInfo(output)

        # self.step.genInfo("Generate traffic by tsung on tga1 and tga2")
        # for i in range(2):
        #     self.tgs[i]['tgsess'].execute("tsung -f http_simple.xml start")
        #
        self.step.genInfo("Running for 120 seconds")
        time.sleep(120)
        self.step.genInfo("kill flows process")
        self.spsessions[0].execute("kill -9 %s" % pid)
        #
        # for i in range(2):
        #     self.tgs[i]['tgsess'].execute('\003', timeout=5)
        #     output = self.tgs[i]['tgsess'].execute('\003', timeout=10)
        #     self.step.genInfo(output)

        output = self.spsessions[0].execute("cat /tmp/flows.log")
        lines = output.splitlines()
        results = list(map(int, lines))
        self.data_graph = results
        handle_data = []
        for data in results:
            if data > 100:
                handle_data.append(data)

        max_value = max(handle_data)
        max_index = handle_data.index(max_value)

        average_value = int(sum(handle_data[-31:-1]) / 30.0)
        # if len(results) >  max_index + 20:
        #     pick_results_p = sum(results[max_index - 30:max_index]) / 30.0
        #     pick_results_m = sum(results[max_index - 15:max_index + 15]) / 30.0
        #     pick_results_n = sum(results[max_index:max_index + 30]) / 30.0
        # else:
        #     pick_results_p = sum(results[max_index - 30:max_index]) / 30.0
        #     pick_results_m = sum(results[max_index - 20:max_index]) / 20.0
        #     pick_results_n = sum(results[max_index - 10:max_index]) / 10.0

        # average_value = int(sum([pick_results_p, pick_results_m, pick_results_n]) / 3.0)
        self.step.genInfo("Max value: %d, index: %d, average: %d" % (max_value, max_index, average_value))
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute("show version")
        self.exportToXLSGraph()

    def createOverlay(self):
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "yotan_acl"
        self.ol_name = "yotan_ol"
        self.bonding_policy = 4
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

            cmds = [x for x in spsession.execute('show running-config').splitlines() if ('system router rtr2' in x or 'system router rtr3' in x) and "security-mode" in x]
            for i in range(len(cmds)):
                spsession.execute('%s label %d' % (' '.join(cmds[i].split()[:5]), i+1))

        self.step.genStep("Add and apply Overlay with %s on GMS." % bonding_policy_map[str(self.bonding_policy)])
        self.step.genStep(
            "Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (
                self.ol_name, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": []},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],
                                     "backup": [], "crossConnect": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout"],
                                           "localBreakout": {}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3)

    def restartChassis(self, vmware_sess=None, vm_host_name = "AVv_L4_L7_A"):
        self.step.genStep("Reboot spirent chassis to test.")
        output = vmware_sess.execute("vim-cmd vmsvc/getallvms | grep %s" % vm_host_name)
        vid = output.splitlines()[-1].split()[0]
        self.step.genInfo("VM guest id is %s" % vid)
        output = vmware_sess.execute("vim-cmd vmsvc/power.getstate %s" % vid)
        self.step.genInfo("VM guest state is %s" % output)
        vmware_sess.execute("vim-cmd vmsvc/power.off %s" % vid)
        time.sleep(2)
        vmware_sess.execute("vim-cmd vmsvc/power.on %s" % vid)
        time.sleep(10)
        output = vmware_sess.execute("vim-cmd vmsvc/power.getstate %s" % vid)
        self.step.genInfo("VM guest state is %s" % output)
        self.step.genStep("Reboot finished.")

    def exportToXLSGraph(self):
        import xlsxwriter
        vxoa_version = getApplianceVersion(self.spsessions[0], 'full')
        workbook = xlsxwriter.Workbook('flow_creation_rate_%s.xlsx' % vxoa_version)
        worksheet = workbook.add_worksheet()
        bold = workbook.add_format({'bold': 1})

        # Add the worksheet data that the charts will refer to.
        headings = ['Seconds', 'Flow Creation Num']

        flow_value = []
        for data in self.data_graph:
            if data > 0:
                flow_value.append(data)

        index_seconds = []
        for i in range(len(flow_value)):
            index_seconds.append(i)

        data = [
            index_seconds,
            flow_value
        ]

        worksheet.write_row('A1', headings, bold)
        worksheet.write_column('A2', data[0])
        worksheet.write_column('B2', data[1])

        # Create a new chart object. In this case an embedded chart.
        chart1 = workbook.add_chart({'type': 'line'})
        chart1.height = 500
        chart1.width = 1000

        # Configure the first series.
        chart1.add_series({
            'name': '=Sheet1!$B$1',
            'categories': '=Sheet1!$A$2:$A$%d' % (len(index_seconds)+1),
            'values': '=Sheet1!$B$2:$B$%d' % (len(index_seconds)+1),
        })

        # Add a chart title and some axis labels.
        chart1.set_title({'name': 'Flow Creation Rate - %s' % vxoa_version})
        chart1.set_x_axis({'name': 'Seconds'})
        chart1.set_y_axis({'name': 'Flow Creation Num'})

        # Set an Excel chart style. Colors with white outline and shadow.
        chart1.set_style(10)

        # Insert the chart into the worksheet (with an offset).
        worksheet.insert_chart('D2', chart1, {'x_offset': 50, 'y_offset': 20})

        workbook.close()

    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.win_sessions[0].close()
            self.vmware_sess1.close()
            self.vmware_sess2.close()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




