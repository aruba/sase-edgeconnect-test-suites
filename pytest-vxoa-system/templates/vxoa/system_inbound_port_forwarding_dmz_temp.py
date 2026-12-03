import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
from api.cli.flowscli import FlowsCli

class SystemInboundPortForwardingDmzTemp(FlowsHelpers, ChangeApplianceModeHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. configure Deployment mode on appliance
    2. Send traffic from WanEm to appliance via specific port(eg.5000)
    3. Verify that traffic should not reaches server without the DMZ rules
    4. Stop traffic
    5. Configure inbound port forwarding rules with DMZ rules
    6. Send traffic from WanEm to appliance via specific port(eg.5000)
    7. Verify that traffic should reaches server from client with the DMZ rules
    8. Stop traffic
    9. Delete the configuration
    10. Send traffic from WanEm to appliance via specific port(eg.5000)
    11. Verify that traffic should not reaches server from client with the DMZ rules
    12. Stop traffic
    author: lyang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['OFFSHORE2-VXA', 'OFFSHORE2-VXC', 'OFFSHORE2-VXB']
        self.sps = []
        self.port_configuration = [
            {
                "srcSubnet": ("0.0.0.0/0"),
                "destSubnet": (lab_credentials.get('ip_0882') + "/32"),
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)

        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))

        assert_true(self.beyond819)

        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name

        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[0]
        self.interfaces = ['wan0', 'wan1']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanem_ip = self.tb_para['WANEM2_DPIP2']
        self.fCli = FlowsCli()
        self.tg_names = ['offshore2-tgb', 'offshore2-tga']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.tgsession = self.tgs[0]['tgsess']
        self.tg_mgmt_addr = self.tgs[0]["mgmt_addr"]

        self.wanemsession = createWanemCliSession(1)
        self.wanem_mgmt_addr = self.wanemsession.session["mgmt_addr"]
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()

        self.gmsrest.delOverlays()
        self.add_gms_interface_label()

        self.gmsrest.renameInterfaceLabels()

        self.tgsession.execute('killall iperf')
        self.wanemsession.execute('killall iperf')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        self.system_mod = 'bridge'
        self.port = 2015
        self.prot = "tcp"
        self.sps_num = 2
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[2]
        self.skip_errors = False
        self.reboot_appliance = False
        self.flowscli = FlowsCli()
        self.init()

    def init(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        self.configureTG()
        self.port_configuration = [
            {
                "srcSubnet": ("0.0.0.0/0"),
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    def changeApplianceMode(self, sps_num=None, tgsession=None, dest_mode="inline"):
        current_system_mode = getSystemMode(self.spsessions[sps_num])
        self.step.genInfo("Current system mode: %s" % current_system_mode)

        self.step.genStep("Change %s to %s mode before testing" % (self.sp_names[sps_num], dest_mode))
        self.changeApplianceTo(spsession=self.spsessions[sps_num], tgsession=tgsession, dest_mode=dest_mode)
        session.waitForAppliancesToReboot([self.spsessions[sps_num]])
        self.step.genInfo("Wait 30 seconds to reboot %s" % self.sp_names[sps_num])
        time.sleep(30)
        self.step.genInfo("Regain appliance session")
        self.spsessions[sps_num].close()
        self.spsessions[sps_num] = ApplianceSession(self.sps[sps_num])
        self.step.genInfo("Wait 30s for services up")
        time.sleep(30)
        sys_mode = getSystemMode(self.spsessions[sps_num])
        self.step.genInfo("Current system mode: %s, expected system mode: %s" % (sys_mode, dest_mode))
        assert_true(dest_mode in sys_mode, 'Switch to %s failed' % dest_mode)

    def configureNAT(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        for i, modeIf in enumerate(b_deployment['modeIfs']):
            if modeIf['ifName'] == 'wan0':
                b_deployment['modeIfs'][i]['applianceIPs'][0]["behindNAT"] = 'auto'
            elif modeIf['ifName'] == 'bvi0':
                b_deployment['modeIfs'][i]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)
        time.sleep(10)

    def change_ip_to_subnet(self, ip, subnet):
        assert_true(str(subnet) in ['8', '16', '24'])
        ip_list = re.split('[.]', ip)
        assert_true(len(ip_list) == 4 and len([x for x in ip_list if int(x) >= 0 and int(x) <= 255]) == 4)
        if subnet == '24':
            ip_list[-1] = '0'
        elif subnet == '16':
            ip_list[-1] = '0'
            ip_list[-2] = '0'
        elif subnet == '8':
            ip_list[-1] = '0'
            ip_list[-2] = '0'
            ip_list[-3] = '0'

        ip_subnet = '.'.join(ip_list)
        return ip_subnet+'/%s' % subnet

    def rebootAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            try:
                self.spsessions[sp].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        else:
            self.spsessions[sp].execute('write memory', timeout=60)
            self.spsessions[sp].execute('reboot')

        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 90 seconds to reboot sps[%s] appliance" % sp)
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def sendTrafficAndVerifyFlowsCount(self, expect):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)
        self.step.genStep("Start traffic from WanEm")
        self.sendTraffic(self.prot)
        time.sleep(100)
        self.step.genInfo("Expected flow count: %s" % expect)
        assert_true(self.fCli.verifyFlowsCount(expected=expect, loops=10, spsession=self.spsessions[self.sps_num], ports=[str(self.port)], dst_ip=self.tg_ip))
        if expect == 1:
            self.verifyFlowDetails(port=self.port, protocol=self.prot)
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)

    def verifyFlowsWithoutDMZ(self):
        self.step.genStep("Delete the Inbound Port Forwarding Rules")
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=[])

        self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
        self.sendTrafficAndVerifyFlowsCount(expect=0)

    def verifyFlowsWithDMZ(self):
        self.step.genStep("Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
            self.prot, self.port))
        self.step.genInfo("nepk:%s, port_configuration: %s" % (self.b_ne,self.port_configuration))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        if self.security_mode == 1:
            # Client should not access servers on lan side with hardened security mode
            self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
            self.sendTrafficAndVerifyFlowsCount(expect=0)
        else:
            self.step.genStep("Verify that traffic reaches iperf %s server" % self.prot)
            self.sendTrafficAndVerifyFlowsCount(expect=1)

        if self.reboot_appliance:
            self.step.genStep(
                "Verify that client can access the configured server and flow is passthrough via wan after reboot.")
            self.rebootAppliance(self.sps_num)
            self.sendTrafficAndVerifyFlowsCount(expect=1)

    def verifyFlowDetails(self, port, protocol):
        self.step.genStep('Verify the flow traffic size in the current flow')
        loop_times = 0
        time.sleep(20)
        self.step.genInfo("Check flow details")
        for loop_times in range(6):
            details = self.getFlowDetailRestByColumns(columns={17: '%s' % port, 26: '%s' % protocol}, other_app='yes')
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
                    #assert_true(int(outbound_lan_bytes) > (2 * 1024 * 1024) / 4)
                    #assert_true(int(outbound_lan_bytes) > 2 * 1024 * 1024)
                    # inbound greater than 200MB
                    assert_true(int(inbound_lan_bytes) > 10000)
                    #assert_true(int(outbound_lan_bytes) > (200 * 1024 * 1024) / 4)
                    #assert_true(int(inbound_lan_bytes) > 200 * 1024 * 1024)
                else:
                    # inbound greater than 1MB
                    assert_true(int(inbound_lan_bytes) > 10000)
                    #assert_true(int(inbound_lan_bytes) > 1 * 1024 * 1024)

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

        self.configure_security_mode(sps_num=self.sps_num)

        self.verifyFlowsWithoutDMZ()

        self.verifyFlowsWithDMZ()

        self.verifyFlowsWithoutDMZ()

        self.after()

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

    def configure_port_forwarding(self, nepk, port_configuration):

        if self.beyond819:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)
        else:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk, port_configuration)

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


    def sendTraffic(self, prot):
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 1000 &' % (self.tg_ip, self.port))

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def configureTG(self):
        self.step.genInfo("Change network on tg")
        sys_mode = getSystemMode(self.spsessions[self.sps_num])
        if sys_mode == 'router-inline':
            dest_mode = 'inline'
        else:
            dest_mode = 'bridge'
        self.step.genInfo("Restarting network service")
        self.tgsession.execute("yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        self.tgsession.execute("service network restart")
        self.step.genInfo("Completed configure TG")
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")

    def add_gms_interface_label(self):
        data={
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
                    "topology": 2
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
        postGmsRestSession(tail_url=GmsRestURL.GMS_INTERFACELABELS, post_data=data)
        time.sleep(30)


    def tearDown_Case(self):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')

    def tearDown(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.wanemsession.close()
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

