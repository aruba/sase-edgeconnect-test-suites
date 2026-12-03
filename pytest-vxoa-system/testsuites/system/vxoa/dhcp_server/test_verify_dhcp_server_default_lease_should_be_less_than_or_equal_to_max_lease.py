import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_default_lease_should_be_less_than_or_equal_to_max_lease,
    pytest.mark.skip()
]
class TestVerifyDhcpServerDefaultLeaseShouldBeLessThanOrEqualToMaxLease(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50989: Verify that DHCP Default lease value should always be smaller or equal to Max lease value
    According to comment in VXOA-49784, we don't need to verify this test case by REST API, so disabled this test case
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.dns = [(lab_credentials.get('ip_0385'))]
        sys_info = getSystemInfo(self.spsessions[0])
        self.lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0]
        self.gw = self.lanIp
        self.rangeStart = 120
        self.rangeEnd = 140
        self.default_lease = 7200
        self.max_lease = 3600
        self.lanVlanId = 0
        self.host = []
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_default_lease_should_be_less_than_or_equal_to_max_lease(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        validate = self.validateDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, default_lease=self.default_lease,
                                           max_lease=self.max_lease)
        self.step.genStep('Validate results: %s' % validate)
        assert_false('err' in validate)
        # Return value should not be None
        assert_false(validate['err'] is None)

        self.after()

    def validateDHCPServer(self, json_data=None, interfaceNO=0, gw="", lanIp=(lab_credentials.get('ip_0846')), rangeStart=30, rangeEnd=40,
                        default_lease=3600, max_lease=3600, lanVlanId=0):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param gw:
        :param lanIp: ip of lan
        :param rangeStart: dhcp ip range start
        :param rangeEnd: dhcp ip range end
        :param default_lease: default lease time in seconds
        :param max_lease: max lease time in seconds
        :return:
        """
        if lanVlanId != 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = str(lanVlanId)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
        if self.dns:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = self.dns
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        if self.ntpd:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = self.ntpd
        else:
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

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = max_lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = default_lease

        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo(ret)

        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)

        return ret
