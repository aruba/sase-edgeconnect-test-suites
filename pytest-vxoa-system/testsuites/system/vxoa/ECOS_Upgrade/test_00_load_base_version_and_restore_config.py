import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.test00_load_base_version_and_restore_config
]
class TEST01LoadBaseVersionAndRestoreConfig(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Downgrade to base version.
    author: Jkumar
    Description Features: ECOS Upgrade Testing.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.allspsessions = []
        self.appliance_names = []
        self.appliance_ips = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
            self.appliance_names.append(sp['name'])
            self.appliance_ips.append(sp['mgmt_addr'])
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # BASE_VXOA_BRANCH=<redacted-ip>_90052
        self.base_vxoa_version = os.environ['BASE_VXOA_BRANCH']
        self.date_of_backup = self.drive_data[self.base_vxoa_version][0]


    def test00_load_base_version_and_restore_config(self):
        """
        file format base_version+appalince name+date(dd_mm_yy)
        """
        self.restore_backup_config(ecos_version=self.base_vxoa_version, app_names=self.appliance_names,
                                       sps=self.sps, dbName="initial")
        time.sleep(360)
        self.allspsessions = []
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
        time.sleep(10)
        self.remove_old_config_from_cli(ecos_version=self.base_vxoa_version, app_names=self.appliance_names,
                                        sp_session=self.allspsessions)
        self.scp_backedup_config_files_to_applaiance(ecos_version=self.base_vxoa_version,app_names=self.appliance_names,sps=self.sps)
        self.restore_backup_config(ecos_version=self.base_vxoa_version,app_names=self.appliance_names,sps=self.sps)
        time.sleep(300)

        self.allspsessions = []
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        # self.allspsessions[0].execute('logging files rotation force')
        assert_true(self.verify_correct_backup_restoration(ecos_version=self.base_vxoa_version,app_names=self.appliance_names,sps=self.sps))

    def tearDown(self):
        try:
         self.step.genInfo("Restore settings as part of Tear down process.")
        # self.removeBIO()
        # self.localtg1sess.close()
        except:
            pass
        finally:
            pass

