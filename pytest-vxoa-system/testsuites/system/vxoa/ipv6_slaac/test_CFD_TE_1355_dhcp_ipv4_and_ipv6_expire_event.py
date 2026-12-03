import pytest
import time
import re
import os, sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_CFD_TE_1355_dhcp_ipv4_and_ipv6_expire_event
]

class test_CFD_TE_1355_dhcp_ipv4_and_ipv6_expire_event(SystemVxoaIPv6SlaacTemp, TestCase):
    """
        VXOA-79661: TE-1355: DHCP v4 and v6 client EXPIRE event is not deleting the ip address from the interface

        Supported Version:<redacted-ip>+
        Category/group: DHCP
        Feature: DHCP IPv4 IPv6
        author: nikhitha

        Steps:
        1. Configure DHCP v4, v6 and radvd on the wanem and set lease time
        2. On Deployment page of appliance, set the IP Mode as DHCPv4+DHCPv6 on wan0 interface
        3. Start dhcpd, radvd and dhcpd6 services on the wanem
        4. Verify that the appliance has acquired IPv4 and IPv6 addresses on wan0 interface
        6. Stop dhcpd, radvd and dhcpd6 services on the wanem
        7. Once the lease-time has expired, verify IPv4 and IPv6 addresses have been removed

    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.wan_intf = self.drive_data['dep_interfaces'][0]                                # wan0
        self.exp_ipv4_network = self.drive_data['ecva_wan0_dhcpv4_network'][0]  # <redacted-ip>/24
        self.exp_ipv4_range = self.drive_data['ecva_wan0_dhcpv4_range'][0]      # 51-69
        self.exp_ipv6_network = self.drive_data['ecva_wan0_dhcpv6_network'][0]  # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan0_dhcpv6_range'][0]      # 60-69
        self.wan_labels = self.drive_data['all_wan_labels']
        self.step = StepGenerator(self.__class__.__doc__)
        self.wanem_sess = createWanemCliSession(0)
        self.wanem_name = self.wanem_sess.session['name']
        self.wanem_mgmt_addr = self.wanem_sess.session['mgmt_addr']
        self.wanem_login = self.wanem_sess.session['login']
        self.wanem_passwd = self.wanem_sess.session['password']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spa_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])


    def test_CFD_TE_1355_dhcp_ipv4_and_ipv6_expire_event(self):

        self.step.genStep("Stop dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")
        self.wanem_sess.execute("systemctl stop dhcpd6")
        self.wanem_sess.execute("systemctl stop radvd")

        self.step.genStep("Clear out dhclient files for wan0 interface on the appliance")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("cd /var/lib/dhclient/")
        self.spsessions[0].execute("rm -f *wan0*")
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("Backup dhcpd.conf, dhcpd6.conf and radvd.conf on %s with .bak extention" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/2dhcpd.conf.bak")
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd6.conf /etc/dhcp/2dhcpd6.conf.bak")
        self.wanem_sess.execute("mv -f /etc/radvd.conf /etc/2radvd.conf.bak")

        self.step.genStep("Change DHCP configurations on the wanem")
        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        from_file = "%s/te_1355_setup_wanem_dhcpd.conf" % file_path
        to_file = "/etc/dhcp/dhcpd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd1 = "sshpass -p %s scp -r %s %s@%s:%s" % (
        self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status1 = os.system(cmd1)
        if exit_status1:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status1))
            sys.exit(1)

        from_file = "%s/te_1355_setup_wanem_dhcpd6.conf" % file_path
        to_file = "/etc/dhcp/dhcpd6.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd2 = "sshpass -p %s scp -r %s %s@%s:%s" % (
        self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status2 = os.system(cmd2)
        if exit_status2:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status2))
            sys.exit(1)

        from_file = "%s/te_1355_setup_wanem_radvd.conf" % file_path
        to_file = "/etc/radvd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd3 = "sshpass -p %s scp -r %s %s@%s:%s" % (
        self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status3 = os.system(cmd3)
        if exit_status3:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status3))
            sys.exit(1)

        self.step.genStep("Configure DHCPv4 and DHCPv6 on the wan0 interface")
        self.config_dhcpv4_and_dhcpv6_ips_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, ipv4_label=self.wan_labels[1], ipv6_label=self.wan_labels[0])

        self.step.genStep("Start dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl start dhcpd")
        dhcpd_status = self.wanem_sess.execute("systemctl status dhcpd")
        self.step.genInfo("dhcpd status on %s is: %s" % (dhcpd_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd_status:
            logger.error("Failed to start dhcpd on %s" % self.wanem_name)
            sys.exit(1)

        self.wanem_sess.execute("systemctl start radvd")
        radvd_status = self.wanem_sess.execute("systemctl status radvd")
        self.step.genInfo("radvd status on %s is: %s" % (radvd_status, self.wanem_name))
        if "Active: active (running)" not in radvd_status:
            logger.error("Failed to start radvd on %s" % self.wanem_name)
            sys.exit(1)

        self.wanem_sess.execute("systemctl start dhcpd6")
        dhcpd6_status = self.wanem_sess.execute("systemctl status dhcpd6")
        self.step.genInfo("dhcpd6 status on %s is: %s" % (dhcpd6_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd6_status:
            logger.error("Failed to start dhcpd6 on %s" % self.wanem_name)
            sys.exit(1)

        time.sleep(60)

        self.step.genStep("Verify if IPv4 and IPv6 addresses are assigned")
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_ipv4_network, ipv4_range=self.exp_ipv4_range,wan_intf=self.wan_intf, is_secondary_addr=True)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,wan_intf=self.wan_intf)

        self.step.genStep("Stop dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")
        self.wanem_sess.execute("systemctl stop dhcpd6")
        self.wanem_sess.execute("systemctl stop radvd")

        time.sleep(200)

        self.step.genStep("Verify IPv4 address has been removed")
        sh_intf_ret = self.spsessions[0].execute("show interfaces %s" % self.wan_intf)
        ipv4_address = [x.strip().split('/')[0] for x in re.findall(r"Secondary address: (.*)\(alias: %s:1\)" % self.wan_intf, sh_intf_ret)]
        assert_equal(len(ipv4_address),0)
        self.step.genInfo("IPv4 address has been removed")

        self.step.genStep("Verify IPv6 address has been removed")
        sh_intf_ret = self.spsessions[0].execute("show interfaces %s" % self.wan_intf)
        ipv6_address = [x.strip().split('/')[0] for x in re.findall(r"IPv6 address:(.*)", sh_intf_ret)]
        for ip in ipv6_address:
            assert_false(re.match(r'^2001:', ip))
        self.step.genInfo("IPv6 address has been removed")

    def tearDown(self):
        try:
            self.step.genStep("Restore original deployment configurations")
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)

            self.step.genStep("Restore original dhcpd.conf, dhcpd6.conf and radvd.conf on %s using backup files" % self.wanem_name)
            self.wanem_sess.execute("mv -f /etc/dhcp/2dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
            self.wanem_sess.execute("mv -f /etc/dhcp/2dhcpd6.conf.bak /etc/dhcp/dhcpd6.conf")
            self.wanem_sess.execute("mv -f /etc/2radvd.conf.bak /etc/radvd.conf")

            self.wanem_sess.execute("rm -f /etc/dhcp/2dhcpd.conf.bak")
            self.wanem_sess.execute("rm -f /etc/dhcp/2dhcpd6.conf.bak")
            self.wanem_sess.execute("rm -f /etc/2radvd.conf.bak")

            self.wanem_sess.execute("systemctl start dhcpd")
            self.wanem_sess.execute("systemctl start radvd")
            self.wanem_sess.execute("systemctl start dhcpd6")

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

