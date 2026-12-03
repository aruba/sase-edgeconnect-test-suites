import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_configuration_on_lan_via_orch
]
class TestVerifyDhcpServerConfigurationOnLanViaOrch(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49664: Verify that DHCP server configuration on LAN from Orchestrator
    author: lyang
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
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.configDHCPViaOrch = True

    def test_verify_dhcp_server_configuration_on_lan_via_orch(self):
        # save init configuration before every changes
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        tg_config = self.get_tg_config(tg=self.tgs[0], interface=1)
        self.step.genStep("Initiate DHCP Discover request")
        self.tgs[0]['tgsess'].execute('cd ~/dhtest-master')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        response = self.tgs[0]['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" in response)
        self.step.genInfo("DHCP response: %s" % response)
        self.tgs[0]['tgsess'].execute('killall dhtest')

        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()

        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        self.tgs[0]['tgsess'].execute('cd ~/dhtest-master')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        response = self.tgs[0]['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" in response)
        self.step.genInfo("DHCP response: %s" % response)

    def setupDHCPServer(self, json_data=None, interfaceNO=0, gw="", lanIp=(lab_credentials.get('ip_0846')), rangeStart=30, rangeEnd=40,
                        lease=10, lanVlanId=0):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param gw:
        :param lanIp: ip of lan
        :param rangeStart: dhcp ip range start
        :param rangeEnd: dhcp ip range end
        :param lease: lease time in minutes
        :return:
        """
        if lanVlanId != 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = str(lanVlanId)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"

        if len(self.host) > 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
            for i in range(len(self.host)):
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"][self.host[i]] = {
                    "mac": self.staticMac[i], "ip": self.staticIp[i]}
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + ".0/24"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeStart)
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeEnd)

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        self.step.genInfo(json_data)
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, json_data)

        self.step.genInfo(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.after()
            self.tgs[0]['tgsess'].execute('killall dhtest')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, self.orig_deploymentjson)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

