import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import appliancehelper
import UpgradeAppliance

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_functionality_when_upgrade_appliance_from_817_to_latest_and_renew
]
class TestVerifyDhcpServerFunctionalityWhenUpgradefrom817tolatest(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-52112:
    Verify DHCP Server functionality with appliance with version 8.1.7 is upgraded to latest with active Clients
    author: lyang
    """

    def init(self):
        if not self.beyond818:
            return
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = self.getMacAddress(self.interfaceName)
        self.configDHCPViaOrch = False
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 300
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.reboot_required = True

        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.final_version = getApplianceVersion(self.spsessions[0], 'full')
        logging.info('Appliance orig version is: ' + self.orig_version)
        logging.info('Appliance final version is: ' + self.final_version)
        self.tb = GmsTestGlobals.getTestbed().name

        self.specified_version = None
        self.test_version = '8.1.7'
        self.empty_db = 0
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]

    def before(self):
        self.empty_db = 0
        self.upgradeToTestVersion()
        self.empty_db = 0

    def test_verify_dhcp_server_functionality_when_upgrade_appliance_from_817_to_latest_and_renew(self):
        self.beyond90 = compareApplianceVersion(self.spsessions[0], '9.0')
        if self.beyond90:
            self.step.genInfo("Skipping Testcase if build is above 9.0")
            return
        if not self.beyond818:
            return
        self.before()
        # Store the data
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        # remove /etc/dhclient.conf file that will impact client gets ip address
        self.tgs[0]['tgsess'].execute("rm -f /etc/dhclient.conf")

        # Configure network on TG if necessary
        self.configTgNetwork()

        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:" % (
            self.interfaceName, self.lanInterfaceName))
        self.enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        self.restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genStep("Check if %s got an ip address." % self.interfaceName)
        assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName) != "")

        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("IP: %s" % ip1)
        gateway1 = self.getGatewayAddress(ip1)
        self.step.genStep("First time the gateway address is: %s" % gateway1)

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.verifyDhcpLeaseState(acuired_ip=ip1, state='active', loop=60)

        # Verify dns server
        res = self.tgs[0]['tgsess'].execute("cat /etc/resolv.conf")
        dns = re.findall(r'nameserver (.*)', res)[0].strip()
        self.step.genInfo("First time the dns is : %s" % dns)
        assert_true(dns in self.dns)
        self.step.genStep("Verify lease file content")
        response = self.getDhcpClientLeases(tg=self.tgs[0], dhclient_lease_file=self.dhclient_lease_file)

        lease = re.findall(r'dhcp-lease-time (\d+)', response)
        self.step.genInfo("default lease time: %s" % lease)
        assert_true(str(self.lease) == lease[-1])

        ip_addresses = re.findall(r'fixed-address ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
        self.step.genInfo("fixed-address: %s" % ip_addresses)
        assert_true(str(ip1) in ip_addresses[-1])

        self.verifyDhcpLeaseState(acuired_ip=ip1, state='active', loop=60)

        self.step.genStep("Upgrade to latest version")
        self.upgradeToOrigVersion()
        self.step.genInfo("Sleep for 180 seconds to make sure lease time reached")
        time.sleep(180)

        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        self.step.genStep("Verify renew IP Address after upgrade")
        self.restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
        for i in range(60):

            ip2 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
            self.step.genInfo("IP: %s" % ip2)
            if ip2 != "":
                break
            time.sleep(1)
        assert_true(ip2 != "")

        # Verify dns server
        res = self.tgs[0]['tgsess'].execute("cat /etc/resolv.conf")
        dns = re.findall(r'nameserver (.*)', res)[0].strip()
        self.step.genInfo("Second time the dns is %s" % dns)
        assert_true(dns in self.dns)
        self.step.genStep("Verify lease file content")
        response = self.getDhcpClientLeases(tg=self.tgs[0], dhclient_lease_file=self.dhclient_lease_file)
        lease = re.findall(r'dhcp-lease-time (\d+)', response)
        self.step.genInfo("Second time the lease time is %s" % lease)
        assert_true(str(self.lease) == lease[-1])

        ip_addresses = re.findall(r'fixed-address ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
        self.step.genInfo("fixed-address: %s" % ip_addresses)
        assert_true(str(ip2) in ip_addresses[-1])
        self.verifyDhcpLeaseState(acuired_ip=ip2, state='active')

    def upgradeToSpecifiedVersion(self):
        self.step.genInfo("Initializing...")
        if self.orig_version != self.specified_version:
            self.step.genStep("Install appliance with version %s using upgrade script." % self.specified_version)
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.specified_version])
            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        if self.empty_db:
            for num, sess in enumerate(self.spsessions):
                sp_num = num + 1
                session.waitForAppliancesToReboot([self.spsessions[num]])
                self.step.genStep("Get appliance SP%s installed system images and boot parameters" % sp_num)
                boot_var_s1 = self.getBootVar(self.spsessions[num])
                self.specified_full_version = appliancehelper.getLatestImageVersion(self.specified_version)
                self.step.genStep("Verify appliance version %s has been installed" % self.specified_full_version)
                assert_true(self.specified_full_version in boot_var_s1['partition'])
                self.step.genStep("Set next boot partition to new installed version and reboot")
                self.switchPartitionAndRebootAppliance(num, self.specified_full_version, self.empty_db)

            for num, sess in enumerate(self.spsessions):
                self.step.genStep(
                    "Verify appliance SP%s version is %s after reboot" % (sp_num, self.specified_full_version))
                current_version = getApplianceVersion(sess, 'full')
                self.step.genInfo("Appliance current version is: %s, expected version is: %s"
                                  % (current_version, self.specified_full_version))
                assert_equal(current_version.strip(), self.specified_full_version)


        self.step.genStep("Verify appliance is installed correctly.")
        for i,sess in enumerate(self.spsessions):
            if len(self.specified_version.split('.')[:]) == 3:
                assert_equal(self.specified_version, getApplianceVersion(sess, 'first_3d_str'))
            else:
                assert_equal(self.specified_version, getApplianceVersion(sess))

    def upgradeToTestVersion(self):
        # Downgrade previous version
        self.specified_version = self.test_version
        self.upgradeToSpecifiedVersion()

    def upgradeToOrigVersion(self):
        # restore to orig version
        self.current_version = getApplianceVersion(self.spsessions[0], 'full')
        logging.info('Appliance current version is: ' + self.current_version)
        if self.current_version != self.final_version:
            self.specified_version = self.final_version
            self.step.genStep("Restore appliance with version %s using upgrade script." % self.specified_version)
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.specified_version])
            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is restored correctly.")
        for i, sess in enumerate(self.spsessions):
            assert_equal(self.specified_version, getApplianceVersion(sess, 'full'))

    def getBootVar(self, sp_session):
        bootvar = {
            'partition': [],
            'last': 1,
            'next': 1
        }
        output = sp_session.execute("show bootvar", timeout=60)
        rows = output.split('\r\n')
        for row in rows:
            if row.strip().startswith('VXOA'):
                version = row.strip().split()[1]
                bootvar['partition'].append(version)
            elif row.strip().startswith('Last'):
                bootvar['last'] = int(row.strip().split(':')[1])
            elif row.strip().startswith('Next'):
                bootvar['next'] = int(row.strip().split(':')[1])
        return bootvar

    def switchPartitionAndRebootAppliance(self, sp, next_version, empty_db=0):
        self.switchPartition(sp, next_version)
        self.rebootAppliance(sp, empty_db)
        self.reconfigAppliance(sp, empty_db)
        self.verifyBootPartition(sp, next_version)

    def switchPartition(self, sp, next_version):
        boot_var = self.getBootVar(self.spsessions[sp])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
            else:
                next_boot = 2
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
            self.spsessions[sp].execute('boot system %d' % next_boot)
            time.sleep(3)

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

    def reconfigAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            self.step.genStep("Appliance become server mode after reboot empty db, need to config again")
            init_script = self.sps[sp]['init_script'].split('\r\n')
            self.step.genStep("Config appliance MAC, interface and license")
            mac_cmd = [x for x in init_script if 'mac address' in x or 'internal' in x or 'create interface' in x]
            list(map(lambda x: self.spsessions[sp].execute(x), mac_cmd))
            self.step.genStep("Reboot appliance after configured MAC")
            self.rebootAppliance(sp)
            self.step.genStep("Config appliance other settings")
            non_mac_cmd = [x for x in init_script if 'mac address' not in x and 'internal' not in x and 'create interface' not in x]
            list(map(lambda x: self.spsessions[sp].execute(x), non_mac_cmd))
            appliancehelper.set_portal_bindings(self.spsessions[sp])
            self.step.genStep("Reboot appliance after configured Other settings")
            self.rebootAppliance(sp)

    def verifyBootPartition(self, sp, next_version):
        ret = getApplianceVersion(self.spsessions[sp], 'full')
        self.step.genStep("Current VXOA version: %s" % ret)
        self.step.genInfo("Verify appliance current boot: %s, expected: %s" % (ret, next_version))
        assert_equal(ret.strip(), next_version)

    def after(self):
        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def getGatewayAddress(self, ip):
        gw = \
        self.tgs[0]['tgsess'].execute("ip route | grep 'default via %s'" % '.'.join(re.split(r'\.', ip)[0:3])).split()[
            2]
        return gw

    def restoreTgNetwork(self, tg, defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list(map(lambda x: tg['tgsess'].execute("ip route add %s" % x), defaultRoute))
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
            "\r".join(orig_interfacecontent), interfaceNO))
        self.restartInterface(tg, interfaceName)

    def tearDown(self):
        try:
            if not self.beyond818:
                return
            self.step.genStep('Restore settings.')
            self.after()
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)

            self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent, self.interfaceNO,
                                  self.interfaceName)
            self.upgradeToOrigVersion()
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


