import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import subprocess

pytestmark = [
    pytest.mark.test00_take_backup_of_existing_config
]
class TEST03TakeBackupOfExistingConfig(SystemVxoaEcosUpgradeTemp, TestCase):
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
        self.date_of_backup=self.drive_data[self.base_vxoa_version][0]



    def test00_take_backup_of_existing_config(self):
        """
        if it is running different config then the backup file name then skip the restoreing of the inital backup.
        attach date to the backup file
        """
        # if self.verify_correct_backup_restoration(ecos_version=self.base_vxoa_version, app_names=self.appliance_names,
        #                                           sps=self.sps):
        #     self.restore_backup_config(ecos_version=self.base_vxoa_version, app_names=self.appliance_names, sps=self.sps,
        #                                dbName="initial")
        #     # for session in self.allspsessions:
        #     #     session.execute("reboot")
        #     #     time.sleep(60)
        #     time.sleep(300)
        #     self.allspsessions=[]
        #     self.sps = ApMgmGlobals.getallAppliance()
        #     for sp in self.sps:
        #         app_sess = ApplianceSession(sp)
        #         self.allspsessions.append(app_sess)
        # self.remove_old_config_from_cli(ecos_version=self.base_vxoa_version,app_names=self.appliance_names,sp_session=self.allspsessions)
        # self.take_backup(ecos_version=self.base_vxoa_version ,app_names=self.appliance_names,sps=self.sps)
        # time.sleep(60)
        self.scp_config_file_from_applaiance(ecos_version=self.base_vxoa_version ,app_names=self.appliance_names,sps=self.sps)

    def tearDown(self):
       pass


    def scp_config_file_from_applaiance(self,ecos_version=None,app_names=None,sps=None):
        toolspath = None
        pythonpath = os.environ["PYTHONPATH"]
        self.step.genStep("scp backedup config files to applaiance")
        for path in pythonpath.split(":"):
            if "/test_tools" in path or "/tools" in path and "selenium" not in path:
                toolspath = path
                logger.info("%s" % toolspath)
        if toolspath is None:
            logger.error("toolspath is empty. please check the pythonpath")
            sys.exit(1)
        for i, sp in enumerate(sps):
            try:
                self.allspsessions[i].execute("ssh server permit-scp-sftp")
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
                time.sleep(5)
            # self.allspsessions[i].execute("ssh server permit-scp-sftp")
            time.sleep(10)
            file_name = ecos_version+'-'+ app_names[i].lower()+self.date_of_backup
            abs_file_path = toolspath + "/ECOS_backup_config/%s" % ecos_version
            scp_cmd='admin@%s:/config/db/%s' % (sp['mgmt_addr'],file_name)
            try:
                logger.info("abs file path:%s" % abs_file_path)
                command = ['sshpass','-p','admin','scp','-o KexAlgorithms=diffie-hellman-group14-sha1', '-o StrictHostKeyChecking=no',scp_cmd,abs_file_path]
                result=subprocess.run(command)
                loger.info("result:%s" % result)
                assert_true(result.returncode==0,"scp failed")
                # assert_true(result['stderr']==None)
            except Exception as e:
                logger.info(e)
                logger.error("%s config file does not exist in the path" % file_name)
                sys.exit()