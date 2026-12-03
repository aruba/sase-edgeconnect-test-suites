import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc01_Verify_User_Config
]
class Test_tc01_Verify_User_Config(systemVxoaSecureLoggingTemp, TestCase):
    '''

    VXOA-63861: test_tc01_Verify_User_Config
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Log Settings: Verify that the User should be able to select/configure all the given Severity level.
    2. Log Settings: Verify that the User should not be able to configure file size that exceeded The limit 50 MB.
    3. Log Settings: Verify that the User should not be able to configure more than 100 log files (Amount of log files you can stored is 100)
    4. Log Settings: Verify that the user should be able to modify configs for all the given fields
    5. Log Facilities Configuration: Verify that the User should be able to Select the log facilities starting from local0 to local7 for "System"
    6. Log Facilities Configuration: Verify that the User should be able to Select the log facilities starting from local0 to local7 for "Flow"
    7. Log Facilities Configuration: Verify that the User should be able to Select the log facilities starting from local0 to local7 for "Audit"
    8. Log Facilities Configuration: Verify that the User should be able to Select the log facilities starting from local0 to local7 for "Ids"
    9. Log Facilities Configuration:: Verify that the user should be able to modify configs for all the given fields
    '''

    def init(self):
        assert_true(self.beyond9200, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9200, "Feature not supported in this version, exiting")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['a', 'b', 'c', 'd']
        self.sps = []
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
       
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.2.0')
        self.init()

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        # self.mac = self.getMacAddress(self.interfaceName)
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        #self.disable_vrf()


    def test_tc01_Verify_User_Config(self):
        self.systemVxoaSecureLoggingTemp()
        sp = self.sps[0]
        self.step.genInfo("===========================================================")
        self.step.genInfo("Verify user config")
        self.step.genInfo("===========================================================")
        pass_flag=0
        self.step.genInfo("Get current logging info")
        for ecv in [self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne]:
            logging_ecv = getGmsRestSession(GmsRestURL.LOGGING %ecv)
            self.step.genInfo(logging_ecv)

        for sp in self.sps:
            logging_config = applianceGetBySp(RestURL.LOGGING_CONFIG, sp)
            orig_logging_config = copy.deepcopy(logging_config)
            self.step.genInfo(logging_config)

            self.step.genInfo("====================================================================================================")
            self.step.genStep("Log Settings: Verify that the User should be able to select/configure all the given Severity level.")
            self.step.genInfo("====================================================================================================")

            self.step.genInfo("Change the severity level")
            for severity in self.drive_data['logging_severity_level']:
                logging_config['min_priority'] = severity
                appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config,sp)
                logging_config_update = applianceGetBySp(RestURL.LOGGING_CONFIG, sp)
                assert_true(logging_config_update['min_priority'] == severity)

            self.step.genInfo("====================================================================================================")
            self.step.genStep("Log Settings: Verify that the User should not be able to configure file size that exceeded The limit 50 MB")
            self.step.genInfo("====================================================================================================")

            self.step.genStep("Change the file size limit to greater than 50MB, config should be denied")
            logging_config['threshold_size'] = self.drive_data['threshold_size'][1]
            try:
                appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, sp)
            except:
                self.step.genInfo("File size cannot be greater than 50MB")
                pass_flag=1
            assert_true(pass_flag)

            self.step.genStep("Log Settings: Verify that the User should be able to configure file size upto the limit 50 MB")
            logging_config['threshold_size'] = self.drive_data['threshold_size'][0]

            self.step.genInfo("====================================================================================================")
            self.step.genStep("Log Settings: Verify that the User should be able to configure upto 100 log files")
            self.step.genInfo("====================================================================================================")

            logging_config['keep_number'] = self.drive_data['keep_number'][1]
            try:
                appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, sp)
                self.step.genInfo("Number of files is in the range of 1 to 100")
                pass_flag = 1
            except:
                pass_flag = 0
                self.step.genInfo("Number of files must be in the range of 1 to 100")
            assert_true(pass_flag)

            self.step.genStep("Log Settings: Verify that the User should not be able to configure more than the limit of 100 log files")
            logging_config['keep_number'] = self.drive_data['keep_number'][2]
            try:
                appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, sp)
                self.step.genInfo("Number of files is in the range of 1 to 100")
                pass_flag = 0
            except:
                pass_flag = 1
                self.step.genInfo("Number of files must be in the range of 1 to 100")
            assert_true(pass_flag)

            self.step.genStep("Log Settings: Verify that the User should not be able to configure less than the limit of 100 log files")
            logging_config['keep_number'] = self.drive_data['keep_number'][0]

            self.step.genInfo("===============================================================================================================")
            self.step.genStep("Log Settings: Verify that the user should be able to modify configs for all the given fields and log facilities")
            self.step.genInfo("===============================================================================================================")

            for log_facilities in range(0,4):# changed due to "Facilities cannot overlap" error <redacted-ip>
                logging_config['system'] ='local'+str(log_facilities)
                logging_config['flow'] = 'local' + str(log_facilities+1)
                logging_config['auditlog'] = 'local' + str(log_facilities+2)
                logging_config['ids'] = 'local' + str(log_facilities+3)
                appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, sp)

            appliancePostBySp(RestURL.LOGGING_CONFIG, orig_logging_config, sp)
        assert_true(pass_flag)


