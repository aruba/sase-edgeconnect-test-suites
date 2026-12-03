import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_verify_dhcp_server_pool_and_options_configured_wrong_alarm_check
]
class TestVerifyDhcpServerPoolAndOptionsConfiguredWrongAlarmCheck(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    VXOA-59664: Verify dhcp server configured with multiple pool and options verify, respective alarm for mis-configuration is captured
    author: bharath.g-m
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        ###dhcp_options list format = [(Option,'Name','Type','Value')]
        self.dhcp_options = [[36, 'ieee802-3-encapsulation', 'Boolean', '1212']
                             ]
        self.dhcp_options_expect=[[36, 'ieee802-3-encapsulation', 'Boolean', 'Y']
                             ]

    def test_tc4_verify_dhcp_server_pool_and_options_configured_wrong_alarm_check(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep("Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, options=self.dhcp_options)

        ######
        # Check for the Alarms
        ######
        # Sleep time to generate the Alarm if any mis-configs in DHCP
        time.sleep(60)
        json_data = applianceGet(RestURL.ALARM)
        self.step.genInfo(str(json_data))
        if "DHCP server mis-configuration" in (str(json_data)):
            self.step.genInfo("Appliance has the Alarm of DHCP server mis-configuration")
        else:
            self.step.genInfo("Configuration of DHCP went on fine")


        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        if "defunct" in ret:
            self.step.genInfo("DHCP Server process is NOT started and in Defunct state")
            new_json_data = applianceGet(RestURL.DEPLOYMENT)
            option_no = str(self.dhcp_options[0][0])
            new_json_data['modeIfs'][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"][option_no] = 'True'
            op = appliancePost(RestURL.DEPLOYMENT, new_json_data)
        else:
            self.step.genInfo("Please check DHCP Server process is started and running")
        time.sleep(5)
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        dhcp_config = self.spsessions[0].execute(" cat /etc/dhcp/dhcpd.conf")
        applianceShellToCli(self.spsessions[0])
        # Check for the dhcpd.conf in the appliance
        self.step.genInfo(dhcp_config)
        for i in range(len(self.dhcp_options)):
            if ((self.dhcp_options[i][0]) == 0):
                self.step.genInfo("Skip as Option 0 is Pad")
            else:
                for line in dhcp_config.splitlines():
                    if ("option" + " " + self.dhcp_options[i][1] + " ") in line:
                        match = re.findall(r'option (.*);',line)
                        dhcp_configured = match[0].split("%s " % self.dhcp_options[i][1])
                        if (str(self.dhcp_options[i][3]) in dhcp_configured[1]):
                            self.step.genInfo("Option %s name %s type %s and Option value %s" % (self.dhcp_options[i][0], self.dhcp_options[i][1], self.dhcp_options[i][2],dhcp_configured[1]))
                        else:
                            self.step.genInfo("Please check Expected :%s Actual: %s" % (str(self.dhcp_options[i][3]), dhcp_configured[1]))


        ######
        # self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
        #                               sessioninterface=self.lanInterfaceName)
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, options=self.dhcp_options,
                                      options_expect=self.dhcp_options_expect, options_check=True)


        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName)

        self.after()

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        self.step.genInfo("IP range start:%s, range end:%s")
        self.step.genInfo("Acquired IP:%s" % acquired_ip)
        assert_true(acquired_ip != "")
        acquired_ip_end = acquired_ip.split(".")[-1]
        assert_true(int(self.rangeStart) <= int(acquired_ip_end) <= int(self.rangeEnd))

    def restoreTgNetwork(self, tg,defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list([tg['tgsess'].execute("ip route add %s" % x) for x in defaultRoute])
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
        "\r".join(orig_interfacecontent), interfaceNO))

        self.restartInterface(tg, interfaceName)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.restoreTgNetwork(self.tgs[1], self.defaultRoute, self.orig_interfacecontent,self.interfaceNO,self.interfaceName)
            list([x.close() for x in self.spsessions])
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


