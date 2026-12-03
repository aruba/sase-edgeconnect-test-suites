import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc02_Verify_Remote_Log_Config
]
class Test_tc02_Verify_Remote_Log_Config(systemVxoaSecureLoggingTemp, TestCase):
    """
    VXOA-63862: test_tc02_Verify_Remote_Log_Config
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Remote Log Receivers: Verify that the User should not be able to configure invalid IP or hostname for (><redacted-ip> builds)
    2. Remote Log Receivers: Verify that the User should be able to configure port from 1 to 65535
    3. Remote Log Receivers: Verify that the User should be able to select/configure all the given protocol (UDP, TCP, TCP SSL)
    4. Remote Log Receivers: Verify that the User should be able to select/configure all the given Severity level.
    5. Remote Log Receivers: Verify that the User should be able to modify/delete configs for all the given fields.

    PS: Copy CA certificate to Appliance using config>>ssl ca cert >> add cert > add key and save
    """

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
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.2.0')

        self.init()
        self.remoteserverIP = self.drive_data['remoteserverIp']
        self.remote_logging = [
            {
            "ip": self.remoteserverIP[0],
            "self": {
                "fac": "local0",
                "min_severity": self.drive_data['logging_severity_level'][1],
                "port": self.drive_data['udp_ports'][0],
                "protocol": self.drive_data['protocol'][0],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
          }
        ]

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        # self.mac = self.getMacAddress(self.interfaceName)
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()



    def test_tc02_Verify_Remote_Log_Config(self):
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

        sp = self.sps[0]
        self.step.genInfo(self.remote_logging)
        self.step.genInfo("====================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should be able to select/configure all the given feilds.")
        self.step.genInfo("====================================================================================================")

        remote_logging_sp=applianceGetBySp(RestURL.LOGGING_REMOTE,sp)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging,sp)
        time.sleep(5)
        remote_logging_config = applianceGetBySp(RestURL.LOGGING_REMOTE, sp)
        self.step.genInfo(remote_logging_config)

        self.step.genInfo("====================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should not be able to configure invalid IP")
        self.step.genInfo("====================================================================================================")
        pass_flag = 0
        try:
            self.remote_logging[0]['ip']="10.80.256.256"
            appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
            if self.beyond9420: #WAD according to the issue VXOA-73766. Instaed of IP, hostnames also allowed to configure
                self.remote_logging[0]['ip'] = "hostname@123%^&$" #Host name with special characters are invalid
                appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        except:
            self.skip_errors = True
            self.step.genInfo("Ip or hostname is invalid")
            pass_flag = 1
            self.remote_logging[0]['ip'] = self.remoteserverIP[0]
        assert_true(pass_flag)

        self.step.genInfo("====================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should not be able to configure port apart from 1 to 65535")
        self.step.genInfo("====================================================================================================")

        for ports in self.drive_data['port_range']:
            try:
                self.remote_logging[0]['self']['port'] = ports
                appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
            except Exception as e:
                self.step.genInfo("port no %s invalid"%ports)
                self.step.genInfo("Exception found %s" %e)
            self.remote_logging[0]['self']['port'] = self.drive_data['udp_ports'][0]

        self.step.genInfo("====================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should be able to configure port from 1 to 65535")
        self.step.genInfo("====================================================================================================")

        for protocol in self.drive_data['protocol']:
            try:
                self.remote_logging[0]['self']['protocol']= protocol
                self.step.genInfo(self.remote_logging)
                appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
            except Exception as e:
                self.step.genInfo("Exception found %s" % e)
                self.step.genInfo("invalid config")

        self.step.genInfo("===========================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should be able to select/configure all the given Severity level.")
        self.step.genInfo("===========================================================================================================")

        self.remote_logging[0]['self']['protocol'] = "UDP"
        severity = self.drive_data['logging_severity_level']
        for sev in severity:
            time.sleep(20)
            self.remote_logging[0]['self']['min_severity'] = sev
            self.step.genInfo(self.remote_logging)
            appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)

        self.step.genInfo("================================================")
        self.step.genStep("Remote Log Receivers: Verify the configs on GMS (TBD).")
        self.step.genInfo("================================================")

        for ecv in [self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne]:
            logging_ecv = getGmsRestSession(GmsRestURL.LOGGING % ecv)
            self.step.genInfo(logging_ecv)


