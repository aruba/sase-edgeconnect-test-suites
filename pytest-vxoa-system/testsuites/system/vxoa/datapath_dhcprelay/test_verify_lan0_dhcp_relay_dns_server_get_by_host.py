import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestVerifyLan0DhcpRelayDnsServerGetByHost,
    pytest.mark.skip()
]
class TestVerifyLan0DhcpRelayDnsServerGetByHost(DhcpHelpers, TestCase):
    """
    vxoa-3557:Verify lan0 dhcp relay dns server configuration get by connected host
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_VerifyLan0DhcpRelayDnsServerGetByHost(self):
        dnsIP = (lab_credentials.get('ip_0385'))
        self.step.genStep(("Configure tga eth1 as dhcp server for providing ip address space of tgb eth1, dns server set to " + lab_credentials.get('ip_0385') + " for example. start dhcpd service."))
        self.__setDNSServer(dnsIP)

        self.step.genStep("In tgb, run interface restart commands. check if eth1 has ip address.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]["tgsess"])
        assert_true(ip.strip() != "")

        self.step.genStep(("Check " + lab_credentials.get('ip_0385') + " in /etc/resolve.conf file."))
        dnsContent = self.tgs[1]["tgsess"].execute("cat /etc/resolve.conf")
        assert_true(dnsIP in dnsContent)

        dnsIP = (lab_credentials.get('ip_0383'))
        self.step.genStep(
            ("Change dns ip to " + lab_credentials.get('ip_0383') + ", Repeat 2 ~ 3 steps."))
        self.__setDNSServer(dnsIP)

        self.step.genStep("In tgb, run interface restart commands. check if eth1 has ip address.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]["tgsess"])
        assert_true(ip.strip() != "")

        self.step.genStep(("Check " + lab_credentials.get('ip_0383') + " in /etc/resolve.conf file."))
        dnsContent = self.tgs[1]["tgsess"].execute("cat /etc/resolve.conf")
        assert_true(dnsIP in dnsContent)

    def __setDNSServer(self, dnsIP):
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["TG2_DPIP"], startIp=100, endIp=120, dns=dnsIP, ntp=(lab_credentials.get('ip_0527')))
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        configure_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "subnet %s netmask %s {\n"
            "range %s %s;\n"
            "option subnet-mask %s;\n"
            "option broadcast-address %s;\n"
            "option routers %s;\n"
            "option domain-name-servers %s;\n"
            "option ntp-servers %s;\n"
            "default-lease-time %s;\n"
            "max-lease-time %s;\n"
            "}\n"
            "subnet %s.0 netmask %s {\n"
            "}\n"
            % (
                dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
                dhcpConfiguration['dhcp_range_from'],
                dhcpConfiguration['dhcp_range_to'],
                dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
                dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
                '.'.join(re.split(r'\.', self.tb_para["TG1_DPIP"])[0:3]), dhcpConfiguration['dhcp_netmask'])
        )
        self.tgs[0]["tgsess"].execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.tgs[0]["tgsess"].execute("service dhcpd restart")

    def tearDown(self):
        try:
            self.step.genInfo("Restore default route on tgb.")
            self.setDefaultRoute(session=self.tgs[1]["tgsess"], defaultRoute=self.defaultRoute)
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
