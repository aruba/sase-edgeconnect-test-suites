import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc04_Verify_Logs_For_All_Severity_Level
]
class Test_tc04_Verify_Logs_For_All_Severity_Level(systemVxoaSecureLoggingTemp, TestCase):


    """
    VXOA-63864: test_tc04_Verify_Logs_For_All_Severity_Level
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Verify the logs on the remote server when Protocol selected as UDP with default port and Severity level =Info, facility=All
    2. Verify the logs on the remote server when Protocol selected as UDP with non-default port and Severity level =Info, facility=All
    3. Verify the logs for all severity level when protocol selected as UDP with default port.
    4. Verify the logs for all severity level when protocol selected as UDP with non-default port.
    5. Verify the logs for all severity level when protocol selected as TCP with default port.
    6. Verify the logs for all severity level when protocol selected as TCP with non-default port.
    7. Verify all the severity level when protocol selected as TCP SSL with non-default port.
    8. Verify all the severity level when protocol selected as TCP SSL with default port.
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
        #self.tgs = createAllTgInfos()
       
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.2.0')
        self.init()
        self.tg_names = ['tga','tgb','tgc','tgd']
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')

        self.remoteserverIP = self.drive_data['remoteserverIp']
        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.remote_logging = [{
            "ip": self.tgaeth1,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['default_port'][0],
                "protocol": self.drive_data['protocol'][0],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
          }]


        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        # self.mac = self.getMacAddress(self.interfaceName)
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()



    def test_tc04_Verify_Logs_For_All_Severity_Level(self):
        self.systemVxoaSecureLoggingTemp()
        sp = self.sps[0]
        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as UDP with default port %s' %self.drive_data['default_port'][0])
        self.step.genInfo("====================================================================================================")

        self.configPortOnServer(protocol="udp",sess=self.tgs[0]['tgsess'],port=self.drive_data['default_port'][0])
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE,self.remote_logging, sp)

        test_failed = False
        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True
        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP with default port %s' %self.drive_data['default_port'][0])
        self.step.genInfo("====================================================================================================")

        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][1]
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['default_port'][0])

        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True
        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as UDP with non default port %s' %self.drive_data['udp_ports'][0])
        self.step.genInfo("====================================================================================================")

        self.remote_logging[0]["self"]["port"] = self.drive_data['udp_ports'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][0]
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        self.configPortOnServer(protocol="udp",sess=self.tgs[0]['tgsess'], port=self.drive_data['udp_ports'][0])

        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True
        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP with non default port %s' %self.drive_data['tcp_ports'][0])
        self.step.genInfo("====================================================================================================")

        self.remote_logging[0]["self"]["port"] = self.drive_data['tcp_ports'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][1]
        self.configPortOnServer(protocol="tcp", sess=self.tgs[0]['tgsess'],port=self.drive_data['tcp_ports'][0])
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)

        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True

        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP SSL with non default port %s' %self.drive_data['tcp_ports'][0])
        self.step.genInfo("====================================================================================================")

        self.genCert(tg=self.tgs[0],sp_name=sp['name'])
        sslCert= self.getCert(tg=self.tgs[0],sp_name=sp['name'])
        self.remote_logging[0]["self"]["port"] = self.drive_data['tcp_ssl'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][2]
        self.remote_logging[0]["self"]["sslCert"] = {}
        self.remote_logging[0]["self"]["sslCert"]["certificateData"] = sslCert[0]
        self.remote_logging[0]["self"]["sslCert"]["keyData"] = sslCert[1]
        self.remote_logging[0]["self"]["sslCert"]["keyPassPhrase"] = sslCert[2]
        self.remote_logging[0]['self']['verifyServerCertificate'] = False
        self.remote_logging[0]['self']['sslCertState'] = {}

        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['tcp_ssl'][0], tcp_ssl=True)

        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)

        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True

        self.step.genInfo("====================================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP SSL with default port %s' %self.drive_data['tcp_ports'][0])
        self.step.genInfo("====================================================================================================")

        self.remote_logging[0]["self"]["port"] = self.drive_data['default_port'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][2]
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['default_port'][0], tcp_ssl=True)

        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(10)
        try:
            self.verifylogging(session=self.tgs[0]['tgsess'])
        except AssertionError as e:
            self.step.genInfo(f"verifylogging failed: {e}")
            test_failed = True
        self.remote_logging[0]['self']['verifyServerCertificate']=False
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        assert_false(test_failed, "Test failed due to verifylogging assertion error")
        """
        for authmode in self.drive_data['authmode']:
            self.step.genInfo("Change the TLS authmode to %s"%authmode)
            self.changeAuthMode(session=self.tgs[0]['tgsess'], authmode=authmode)
            time.sleep(60)
            if authmode == "fingerprint":
                self.remote_logging[0]['self']['verifyServerCertificate'] = False
                appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
                time.sleep(30)
            self.verifylogging(session=self.tgs[0]['tgsess'])
        """



