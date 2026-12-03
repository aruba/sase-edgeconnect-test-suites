import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.test_verify_dhcpserver_CFD,
    pytest.mark.dhcp_relay_on_vrf
]
class TestDhcpServerCFD(SystemVxoaDhcpRelayVrfTemp,TestCase):
    """
        VXOA-62028:          TE-929 CFD Automation VXOA-59235 Dhcp server setting getting removed when lan segment
        moved to another
        author:             Pavan
        Category/group:     test_verify_dhcpserver_CFD,dhcp_relay_on_vrf
        Feature:            DHCP Server / DHCP Relay
        CFD:                VXOA-59235 and TE-929
        Supported version:  <redacted-ip>

        Steps:
        1.Enable segment (red and green) and configure vrfx to the LAN interface
        2.configure DHCP server or DHCP relay on LAN interface
        3.Change VRFX to VRFY (from red to green and vice-versa) on the LAN  interface.
        4.Verify DHCP server/relay configs are not getting deleted when VRF is changed.

        Testcases:
        1.Verify DHCP relay Process is up and running when moved from default segment to VRF-RED segment
        2.Vefify DHCP relay process is up and running when moved from VRF-RED segment to VRF-GREEN segment
        3.Verify DHCP Server Process is up and running when moved from default segment to VRF-GREEN segment
        4.Vefify DHCP Server process is up and running when moved from VRF-GREEN segment to VRF-RED segment
    """
    def init(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.base_vrfs = self.drive_data['base_vrfs']
        self.base_zones = self.drive_data['base_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.interfaceNO = [0, 1, 2]
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = ['0','1']
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = 1
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.dhcpclient = self.tgs[1]
        self.dhcprelay = self.sps[1]
        self.dhcpserver = self.tgs[0]
        self.dhcpserver_new = self.sps[0]
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf = self.interfaceName[0])
        self.dhcpserverip = self.getTgIpAddress(tg = self.dhcpserver, intf = self.interfaceName[0])
        self.relayip = self.sp2lan1
        self.policy =['append']
        self.vxb_wan0 = self.sp2wan0
        self.vxb_lan0 = self.sp2lan0
        self.prefix = ".0/24"
        self.gw = self.drive_data['dhcp_gw'][0]
        self.rangeStart = self.drive_data['rangeStart'][0]
        self.rangeEnd = self.drive_data['rangeEnd'][0]
        self.lease = self.drive_data['lease'][0]
        self.lanVlanId = 0
        self.host = []
        self.serverip = self.drive_data['server_ip'][0]

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        json_data_server = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcpserver_new)
        self.orig_deploymentjson_server = copy.deepcopy(json_data_server)
        self.step.genInfo(str(json_data_server))
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        self.master = compareApplianceVersion(self.spsessions[0], ('0.0.0.0'))
        assert_true(self.beyond9030,"Feature not supported in this version, exiting")

    def test_verify_dhcpserver_CFD(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC1: relay ===> VRFY-Red | Changing the LAN segment from DEFAULT to RED")
        self.step.genInfo("===========================================================================")

        # Update the VRF segments as per the testcase requirements
        self.Update_vrf_deployment(self.sps[1], "lan0", self.redSeg_id)
        time.sleep(60)

        self.configOverlay()

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcprelay)
        self.setupDHCPRelay(json_data, interfaceNO=self.interfaceNO[0], dhcpserver=self.dhcpserverip,
                            policy=self.policy[0], dhcprelay=self.dhcprelay)
        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC2: relay ==> Green segment | Changing the LAN segment from RED to GREEN  ")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[1], "lan0", self.greenSeg_id)
        time.sleep(60)

        self.verifyDHCPRelayConfigurationByCLI(dhcprelay=self.dhcprelay)

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC3: Server ===>  VRFX-Green | Changing the LAN segment from DEFAULT T0 GREEN ")
        self.step.genInfo("===========================================================================")

        # Update the VRF segments as per the testcase requirements
        self.Update_vrf_deployment(self.sps[0], "lan0", self.greenSeg_id)
        time.sleep(60)

        self.json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dhcpserver_new)
        self.setApplianceDHCPServer(self.json_data,self.interfaceNO[0],self.gw,self.serverip,self.rangeStart,
                                    self.rangeEnd,self.lease, sp = self.dhcpserver_new)
        time.sleep(30)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC4: Server ==> RED segment | Changing the LAN segment from GREEN to RED  ")
        self.step.genInfo("===========================================================================")

        self.Update_vrf_deployment(self.sps[0], "lan0", self.redSeg_id)
        time.sleep(60)

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

    def setApplianceDHCPServer(self, json_data = None, interfaceNO=0, gw="", lanIp=(lab_credentials.get('ip_0846')), rangeStart=30,rangeEnd=40, lease=10,sp=''):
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

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + ".0/24"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + "." + str(rangeStart)
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(re.split(r'\.',lanIp)[0:3]) + "." + str(rangeEnd)

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        self.step.genInfo(json_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data,sp)
        self.step.genInfo(ret)