import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.inbound_port_forwarding_dmz_multiple_wan_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_multiple_wan_interfaces
]
class TestPortForwardingDMZILRMMultipleWanInterfaces(TestCase):
    """
    VXOA-45418 - Verify DMZ with multiple WAN Interfaces in routed mode..
    author: lyang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        #self.sp_names = ['SYSTEST3-VXA', 'SYSTEST3-VXB']
        self.tb = GmsTestGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo("Testbed: %s" % self.tb)
        if self.tb.lower() == "pvx100systest9":
            self.sp_names = ['SYSTEST9-ECVA', 'SYSTEST9-ECVB']
        elif self.tb.lower() == "pvx100systest3":
            self.sp_names = ['SYSTEST3-VXA', 'SYSTEST3-VXB']
        elif self.tb_para['testbed_type']=="hardware":
            self.sp_names = ['autopfb-eclh-a', 'autopfb-ecxlh-b']
        else:
            self.step.genWarning("Testbed should be either Systest3 /Systest9/HW Setup")

        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)

        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        # CLI Sessions for both appliances


        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.interfaces = ['wan0', 'wan1']

        self.fCli = FlowsCli()
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.tgsession = self.tgb['tgsess']
        self.tg_mgmt_addr = self.tgb["mgmt_addr"]

        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]

        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()

        self.step.genStep("Removing applied pverlays from the appliances and deleting the overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.addInterfaceLabels()

        self.gmsrest.renameInterfaceLabels()

        self.tgsession.execute('killall iperf')
        self.wanemsessions[0].execute('killall iperf')
        self.wanemsessions[1].execute('killall iperf')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        if self.tb_para['testbed_type'] == "hardware":
            self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        else:
            self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.skip_errors = False
        self.reboot_appliance = False
        self.flowscli = FlowsCli()
        self.init()

    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.prot = 'tcp'
        self.port = 2015
        self.sps_num = 1

    def addInterfaceLabels(self):
        set_labels = {
            "wan": {
                "1": {
                    "name": "MPLS",
                    "active": True,
                    "topology": 0
                },
                "2": {
                    "name": "Internet",
                    "active": True,
                    "topology": 0
                },
                "3": {
                    "name": "LTE",
                    "active": True,
                    "topology": 0
                }
            },
            "lan": {
                "4": {
                    "name": "Voice",
                    "active": True,
                    "topology": 0
                },
                "5": {
                    "name": "Data",
                    "active": True,
                    "topology": 0
                }
            }
        }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        assert_true(self.system_mod in sys_info['System Mode'])
        # self.tg_ip is set after config TG
        self.tg_eth1_ip = self.tgsession.execute("ip addr show eth1 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.tg_eth2_ip = self.tgsession.execute("ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.wanem1_ip = self.wanemsessions[0].execute("ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.wanem2_ip = self.wanemsessions[1].execute("ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")

        self.port_configuration = [
            {
                "srcSubnet": "%s" % ('0.0.0.0/0'),
                "destSubnet": "%s/32" % self.tg_eth1_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            },
            {
                "srcSubnet": "%s" % ('0.0.0.0/0'),
                "destSubnet": "%s/32" % self.tg_eth2_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def after(self):
        pass

    def configure_port_forwarding(self, nepk, port_configuration):
        self.step.genStep("Configure DMZ with GMS rest api")
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)
        assert_true(self.verify_port_forwarding(nepk, port_configuration))

    def verify_port_forwarding(self, nepk, port_configuration):
        logging.info("Verify DMZ configuration.")
        for i in range(20):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            destSubnet = [x['destSubnet'] for x in current_port_forwarding]
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if len(port_configuration) == 0:
                if len(destSubnet) == 0:
                    self.step.genInfo("Pass: expected no portForwarding configured")
                    return True
            elif destSubnet[0] == port_configuration[0]['destSubnet']:
                self.step.genInfo("Pass: portForwarding configured")
                return True
            time.sleep(5)
        self.step.genInfo("Fail: portForwarding is not configured correctly")
        return False

    def verifyFlowsWithDMZ(self):

        if self.security_mode == 1:
            # Client should not access servers on lan side with hardened security mode
            self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
            self.sendTrafficAndVerifyFlowsCount(expect=0)
        else:
            self.step.genStep("Verify that traffic reaches iperf %s server" % self.prot)
            self.sendTrafficAndVerifyFlowsCount(expect=2)

        if self.reboot_appliance:
            self.step.genStep(
                "Verify that client can access the configured server and flow is passthrough via wan after reboot.")
            self.rebootAppliance(self.sps_num)
            self.sendTrafficAndVerifyFlowsCount(expect=1)

    def sendTrafficAndVerifyFlowsCount(self, expect):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsessions[0].execute("killall iperf")
        self.wanemsessions[1].execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)
        self.step.genStep("Start traffic from WanEm")
        self.sendTraffic()
        self.step.genInfo("Expected flow count: %s" % expect)
        assert_true(self.fCli.verifyFlowsCount(expected=expect, loops=10, spsession=self.spsessions[self.sps_num], ports=[str(self.port)]))
        if expect == 2:
            self.verifyFlowDetails(wanem_ip=self.wanem1_ip, tg_ip=self.tg_eth1_ip)
            self.verifyFlowDetails(wanem_ip=self.wanem2_ip, tg_ip=self.tg_eth2_ip)
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsessions[0].execute("killall iperf")
        self.wanemsessions[1].execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)

    def sendTraffic(self):
        self.step.genInfo('nohup iperf -s -p %d &' % self.port)
        self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
        time.sleep(2)

        self.step.genInfo('nohup iperf -c %s -p %d -B %s -t 120 &' % (self.tg_eth1_ip, self.port, self.wanem1_ip))
        self.wanemsessions[0].execute('nohup iperf -c %s -p %d -B %s -t 120 &' % (self.tg_eth1_ip, self.port, self.wanem1_ip))
        self.step.genInfo('nohup iperf -c %s -p %d -B %s -t 120 &' % (self.tg_eth2_ip, self.port, self.wanem2_ip))
        self.wanemsessions[1].execute('nohup iperf -c %s -p %d -B %s -t 120 &' % (self.tg_eth2_ip, self.port, self.wanem2_ip))

        self.step.genStep("Sleep 15 seconds")
        time.sleep(60)

    def configure_security_mode(self, sps_num):
        self.step.genStep("Configure mode on spb")
        running_config = self.spsessions[sps_num].execute('show running-config').splitlines()
        for interface in self.interfaces:
            self.step.genStep("Configure %s mode with security mode %s firewall for %s" % (
            self.system_mod, self.security_mode_text[self.security_mode], interface))
            self.spsessions[sps_num].execute("interface %s security-mode %d" % (interface, self.security_mode))
            self.spsessions[sps_num].execute("no cli session paging enable")
            if self.system_mod == 'inline':
                rtr = re.findall(r'system router (.*?) create interface.*',
                                 [x for x in running_config if 'system router rtr' in x and "create interface %s" % interface in x][0])
                cmds = [x for x in running_config if 'system router %s' % rtr[0] in x and "security-mode" in x]
                for i in range(len(cmds)):
                    self.spsessions[sps_num].execute('%s %d' % (' '.join(cmds[i].split()[:6]), self.security_mode))

    def verifyFlowDetails(self, wanem_ip, tg_ip):
        port = '2015'
        loop_times = 0
        for loop_times in range(6):
            details = self.getFlowDetailRestByIPs(val=port, ips=[wanem_ip.lower(), tg_ip.lower()], other_app='yes')
            self.step.genInfo("Flow details: %s" % details)
            if len(details) > 0:
                outbound_lan_bytes = details['General']['Stats']['Outbound LAN bytes']
                inbound_lan_bytes = details['General']['Stats']['Inbound LAN bytes']
                self.step.genInfo('Outbound LAN bytes: %s' % outbound_lan_bytes)
                self.step.genInfo('Inbound LAN bytes: %s' % inbound_lan_bytes)
                outbound_lan_bytes.replace(',', '')
                inbound_lan_bytes.replace(',', '')
                # outbound greater than 2MB
                # Skip for UDP protocol
                if self.prot == "tcp":
                    assert_true(int(outbound_lan_bytes) > 10000)
                    #assert_true(int(outbound_lan_bytes) > 2 * 1024 * 1024)
                    # inbound greater than 200MB
                    assert_true(int(inbound_lan_bytes) > 10000)
                    #assert_true(int(inbound_lan_bytes) > 200 * 1024 * 1024)
                else:
                    # inbound greater than 1MB
                    assert_true(int(inbound_lan_bytes) > 10000/4)
                    #assert_true(int(inbound_lan_bytes) > 1 * 1024 * 1024/4)

                break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips or str(x[16]) in ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()
        self.step.genInfo("nepk:%s, port_configuration: %s" % (self.b_ne, self.port_configuration))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)

        self.configure_security_mode(sps_num=self.sps_num)

        self.verifyFlowsWithDMZ()

        self.security_mode = self.security_modes[2]

        self.configure_security_mode(sps_num=self.sps_num)

        self.verifyFlowsWithDMZ()

        self.after()

    def test_portforwarding_dmz_ilrm_multiple_wan_interfaces(self):
        self.systemInboundPortForwardingDMZTemp()

    def tearDown_Case(self):
        self.security_mode = self.security_modes[0]
        self.step.genStep("Configure mode on spb")
        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=[])
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsessions[0].execute("killall iperf")
        self.wanemsessions[1].execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')

    def tearDown(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return
        try:
            self.step.genStep('Restore all settings.')
            self.tearDown_Case()
            self.wanemsessions[0].close()
            self.wanemsessions[1].close()
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
