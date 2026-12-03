import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientRenewWhenServerRestart
]
class TestDhcpClientRenewWhenServerRestart(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3202:Verify appliance could renew the IP when the IP is available
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Nodes info for both appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Session for wan emulator
        self.wansession = createWanemCliSession()
        self.fname = "vxoa-3202.log"
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', tb_para['SP1_APPIP'])[0] + '0'
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def test_DhcpClientRenewWhenServerRestart(self):
        self.step.genStep("Enable DHCP for wan0.")
        # Defined in class DhcpHelpers, enable dhcp for wan0 on spa
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        response = self.spsessions[0].execute("show system")
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        
        self.step.genStep("Stop dhcpd service on wanem and wait for few minutes.")
        # Switch appliance to shell to capture logs
        applianceCliToShell(self.spsessions[0])
        self.wansession.execute("service dhcpd stop")
        self.spsessions[0].execute("nohup tail -f /var/log/messages|grep -i dhcp > %s &" % self.fname)
        time.sleep(800)
        self.spsessions[0].execute("killall -9 tail")
        log = self.spsessions[0].execute("cat %s" % self.fname)
        self.spsessions[0].execute("rm -f %s" % self.fname)
        applianceShellToCli(self.spsessions[0])
        
        self.step.genStep("Verify appliance couldn't renew the IP and wan interface should go down along with tunnel.")
        # For 8.1.4:
        # [admin@systest3-vxa root]# tail -f /var/log/messages|grep -i dhcp
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: Received DHCP OVERRIDE SET action...
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] enabled = false (bool)
        # For 8.1.5:
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] is_dhcp = true (bool)
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [2] enabled = false (bool)
        self.step.genInfo('Get spa version: %s' % self.sp_version)

        if self.sp_version > 814:
            assert_true("[0] ifname = wan0 (string)" in log)
            assert_true("[1] is_dhcp = true (bool)" in log)
            assert_true("[2] enabled = false (bool)" in log)
        else :
            assert_true("Received DHCP OVERRIDE SET action" in log)
            assert_true("[0] ifname = wan0 (string)" in log)
            assert_true("[1] enabled = false (bool)" in log)

        self.step.genStep("Appliance should frequently attempt to renew IP.")
        # [admin@systest3-vxa root]# tail -f /var/log/messages|grep -i dhcp
        # Feb 18 05:41:32 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 3
        # Feb 18 05:41:35 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 8
        # Feb 18 05:41:43 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 16
        # Feb 18 05:41:59 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 11
        # Feb 18 05:42:10 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 17
        # Feb 18 05:42:27 2016 systest3-vxa dhclient: DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 6
        # Feb 18 05:42:33 2016 systest3-vxa dhclient: No DHCPOFFERS received.
        assert_true(("DHCPDISCOVER on wan0 to 255.255.255.255 port 67") in log)
        assert_true("No DHCPOFFERS received." in log)
        
        self.step.genStep("Start dhcpd service on wanem again and wait for few minutes.")
        self.wansession.execute("service dhcpd restart")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup tail -f /var/log/messages|grep -i dhcp > %s &" % self.fname)
        time.sleep(360)
        self.spsessions[0].execute("killall -9 tail")
        log = self.spsessions[0].execute("cat %s" % self.fname)
        self.spsessions[0].execute("rm -f %s" % self.fname)
        applianceShellToCli(self.spsessions[0])
        
        self.step.genStep("Verify interface should go up.")
        # [admin@systest3-vxa root]# tail -f /var/log/messages|grep -i dhcp
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: Received DHCP OVERRIDE SET action...
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] ip = <redacted-ip> (ipaddr)
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [2] netmask = 255.255.255.0 (ipaddr)
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [3] nh = <redacted-ip> (ipaddr)
        # Feb 18 06:30:30 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [4] enabled = true (bool)
        # for 8.1.5
        # Apr 25 15:24:17 2017 SYSTEST3-VXA mgmtd[1786]: TID 140011805427472: [mgmtd.INFO]: ACTION: [4] is_dhcp = true (bool)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] ip = <redacted-ip> (ipaddr)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [2] netmask = 255.255.255.0 (ipaddr)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [3] nh = <redacted-ip> (ipaddr)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [4] is_dhcp = true (bool)
        # Apr 25 15:24:17 2017 SYSTEST3-VXA tunneld[2057]: TID 140681463035680: [tunneld.NOTICE]: ctun_dhcp_response_handler: [5] enabled = true (bool)
        if self.sp_version > 814 :
            assert_true("[0] ifname = wan0 (string)" in log)
            assert_true("[4] is_dhcp = true (bool)" in log)
            assert_true("[5] enabled = true (bool)" in log)
        else:
            assert_true("Received DHCP OVERRIDE SET action" in log)
            assert_true("[0] ifname = wan0 (string)" in log)
            assert_true("[4] enabled = true (bool)" in log)
        
        self.step.genStep("Verify related overlay/underlay tunnel goes up.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        
        self.step.genStep("Verify appliance shouldn't require to be rebooted.")
        response = self.spsessions[0].execute("show system")
        assert_false('REBOOT REQUIRED' in response)

    def tearDown(self):
        try:
            # Defined in class DhcpHelpers, restore interfaces to init settings
            # To use default static IP instead of DHCP IP
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            self.wansession.execute("service dhcpd start")
            closeWanemCliSession(self.wansession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
