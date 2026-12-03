import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestChangeDhcpServerIpRangeForConnectedHostWorks,
    pytest.mark.skip()
]
class TestChangeDhcpServerIpRangeForConnectedHostWorks(DhcpHelpers, TestCase):
    """
    vxoa-3554:Change dhcp server ip range for connected host works
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_ChangeDhcpServerIpRangeForConnectedHostWorks(self):
        ipStart1 = 100
        ipEnd1 = 120
        self.step.genStep("Configure tga dhcp server from %d to %d" %(ipStart1, ipEnd1))
        self.__setIpRange(startIp=ipStart1, endIp=ipEnd1)

        self.step.genStep("In tgb, run interface restart commands. And you will lost connection to tgb.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        res = None
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        ip1 = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]["tgsess"])
        assert_true(ip1.strip() != "")
        self.step.genInfo("Get ip address first time: %s" % ip1)

        ipStart2 = 130
        ipEnd2 = 140
        self.step.genStep("Configure tga dhcp server from %d to %d" % (ipStart2, ipEnd2))
        self.__setIpRange(startIp=ipStart2, endIp=ipEnd2)

        self.step.genStep("In tgb, run interface restart commands. And you will lost connection to tgb.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        self.step.genStep("In tga, login to tgb by mgmt0/eth2 ip address, Check eth1 has ip address.")
        ip2 = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]["tgsess"])
        assert_true(ip2.strip() != "")
        self.step.genInfo("Get ip address second time: %s" % ip2)
        assert_true(ip1 != ip2)

    def __setIpRange(self, startIp=100, endIp=120):
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["TG2_DPIP"], startIp=startIp, endIp=endIp, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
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