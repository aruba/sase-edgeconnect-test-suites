import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_verification_with_upgrade_appliance,
    pytest.mark.skip()
]
class TestAVCAppDefinitionWithUpgradeAppliance(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30664: AVC_App Definition with Upgrade the appliance, supports 8.1.7+
    author: lyang
    """

    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        logging.info('Appliance orig version is: ' + self.orig_version)
        self.test_version = ''
        self.tb = GmsTestGlobals.getTestbed().name
        self.onlyUpgrade = True
        self.specified_version = None

        curVer_list = re.split(r'\.', self.orig_version)
        self.final_version = self.orig_version
        if int(curVer_list[2]) >= 7:
            pre_ver = int(curVer_list[2]) - 1
            self.test_version = '8.1.%s' % str(pre_ver)
        assert_false(self.test_version == '')
        self.empty_db = 0
        for num, sess in enumerate(self.spsessions):
            boot_var_s1 = self.getBootVar(sess)

    def setVariables(self):
        if self.app_definition_type == "IP Protocol":
            # IP Protocol
            self.port = 0
            self.protocol = 200
            self.protocol_name = "test_ip_protocol"
            self.protocol_desc = "test_ip_protocol"
        elif self.app_definition_type == "TCP Port":
            # TCP Port
            self.port = 1011
            self.protocol = 6
            self.protocol_name = "tcp_port_test"
            self.protocol_desc = "test_TCP_Port"
        elif self.app_definition_type == "UDP Port":
            # UDP Port
            self.port = 1015
            self.protocol = 17
            self.protocol_name = "udp_port_test"
            self.protocol_desc = "test_UDP_Port"
        elif self.app_definition_type == "Domain Name":
            # Domain Name
            self.domain = self.drive_data['domain'][0]
            self.domain_name = "towords"
            self.domain_desc = "www.towords.com"
            self.port = self.drive_data['dns_name'][1]
        else:
            # Address Map
            self.ip_start = '.'.join(re.split(r'\.', self.dns_name_ip)[0:2]) + '.0.0'
            self.ip_end = '.'.join(re.split(r'\.', self.dns_name_ip)[0:2]) + '.255.255'
            self.address_map_name = "towords"
            self.address_map_desc = "towords_desc"
            self.country = "China"
            self.country_code = "CN"
            self.org = "towords.ld"
            self.port = self.drive_data['dns_name'][1]

    def before(self):
        self.empty_db = 1
        self.upgradeToTestVersion()
        self.empty_db = 0

        app_definition_type_list = self.drive_data['app_definition_type']
        app_definition_type_list = self.splitOptons(app_definition_type_list[:-1])
        for type in app_definition_type_list:
            self.app_definition_type = type
            self.step.genInfo("Creating the new app definition with type %s ... on test version." % self.app_definition_type)
            self.setVariables()
            self.createAppDefinition()
            self.verifyAppDefinitionOnGMS()
            self.verifyAppDefinitionOnAppliance()
            time.sleep(30)

    def splitOptons(self, opton_list):
        tempList = []
        for optionStr in opton_list:
            if optionStr.find('-') > 0:
                optons = optionStr.split('-')
                startOption = int(optons[0])
                endOption = int(optons[1])
                for i in range(startOption, endOption+1):
                    tempList.append(i)
            else:
                tempList.append(optionStr)
        return tempList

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

    def upgradeToFinalVersion(self):
        self.specified_version = self.final_version
        self.upgradeToSpecifiedVersion()

        app_definition_type_list = self.drive_data['app_definition_type']
        app_definition_type_list = self.splitOptons(app_definition_type_list[:-1])
        for type in app_definition_type_list:
            self.app_definition_type = type
            self.step.genInfo("Checking whether the new app definition with type %s is on final versin..." % self.app_definition_type)
            self.setVariables()
            self.verifyAppDefinitionOnGMS()
            self.verifyAppDefinitionOnAppliance()
            time.sleep(30)

    def upgradeToOrigVersion(self):
        #restore to orig version
        self.current_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        logging.info('Appliance current version is: ' + self.current_version)
        if self.current_version != self.orig_version:
            self.specified_version = self.orig_version
            self.step.genStep("Restore appliance with version %s using upgrade script." % self.specified_version)
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.specified_version])
            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is restored correctly.")
        for i, sess in enumerate(self.spsessions):
            assert_equal(self.specified_version, getApplianceVersion(sess, 'first_3d_str'))

    def after(self):
        self.upgradeToOrigVersion()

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

    def deleteAppDefinition(self):
        app_definition_type_list = self.drive_data['app_definition_type']
        app_definition_type_list = self.splitOptons(app_definition_type_list[:-1])

        for type in app_definition_type_list:
            self.app_definition_type = type
            self.step.genInfo("Deleting the new app definition with type %s is on current versin..." % self.app_definition_type)
            self.setVariables()

            if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol))
            elif self.app_definition_type == "Domain Name":
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain)
            else:
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST % (self.iptoint(self.ip_start), self.iptoint(self.ip_end)))

    def test_avc_app_definition_verification_with_upgrade_appliance(self):
        self.systemVxoaAvcAppDefinitionTemp()
