import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal

pytestmark = [
    pytest.mark.systemtest_vxoa_configuration,
    pytest.mark.test_configuration_backup_restore
]
class TestApplianceConfigurationBackupRestore(ConfigurationCli, TestCase):
    """
    Test appliance configuration backup and restore feature.
    author: swu
    Testlink: vxoa-3108
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())

    def test_ApplianceConfigurationBackupRestore(self):
        self.step.genStep("Get current configuration file")
        current_file = self.getActiveConfigurationFile(self.spsession)

        backup_file_name = "initial_" + time.strftime('%Y%m%d%H%M%S')
        self.step.genStep("Backup appliance configuration")
        cmd = "configuration copy %s %s" % (current_file, backup_file_name)
        self.spsession.execute(cmd)
        current_file_content = self.spsession.execute("show configuration files %s" % current_file).split('\n', 1)[-1]
        backup_file_content = self.spsession.execute("show configuration files %s" % backup_file_name).split('\n', 1)[-1]

        assert_equal(current_file_content, backup_file_content)

        self.step.genStep("Change settings and write memory")
        new_banner = time.strftime('%Y%m%d%H%M%S')
        self.spsession.execute("banner motd %s" % new_banner)
        self.spsession.execute("write memory")

        current_file_content = self.spsession.execute("show configuration files %s" % current_file).split('\n', 1)[-1]
        assert_not_equal(current_file_content, backup_file_content)

        self.step.genStep("Restore appliance configuration")
        cmd = "configuration reboot-next " + backup_file_name
        self.spsession.execute(cmd)
        self.spsession.execute('y')

        waitForAppliancesToReboot([self.spsession])

        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        active_file = self.getActiveConfigurationFile(self.spsession)
        self.step.genStep("Verify if appliance configuration restored")
        self.step.genInfo("active_file: %s, backup_file: %s" % (active_file, backup_file_name))
        assert_equal(active_file, backup_file_name, "Restore appliance configuration failed!")

        self.step.genInfo("Configurations have been restored correctly")
        active_file_content = self.spsession.execute("show configuration files %s" % active_file).split('\n', 1)[-1] 
        assert_equal(active_file_content, backup_file_content)

        self.step.genStep("Verify the changed configuration is not in active configuration")
        assert_false("banner motd %s" % new_banner in active_file_content)
    def tearDown(self):
        try:
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
