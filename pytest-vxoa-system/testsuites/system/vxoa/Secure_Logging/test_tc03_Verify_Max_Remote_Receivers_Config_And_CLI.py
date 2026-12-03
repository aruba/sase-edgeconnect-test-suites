import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.systemtest_secure_max_remote_logging,
    pytest.mark.test_tc03_Verify_Remote_Log_Config
]
class Test_tc03_Verify_Remote_Log_Config(systemVxoaSecureLoggingTemp, TestCase):
    """
    VXOA-63863: test_tc03_Verify_Remote_Log_Config
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Remote Log Receivers: Verify that the User should be able to configure max number of remote log receivers is 8
    2. Logging: all the configued values should reflect in CLI.   (show logging)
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
        self.remote_logging = {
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


        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        # self.mac = self.getMacAddress(self.interfaceName)
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()



    def test_tc03_Verify_Remote_Log_Config(self):
        self.systemVxoaSecureLoggingTemp()
        sp = self.sps[0]
        self.step.genInfo("===========================================================")
        self.step.genInfo("Verify user config")
        self.step.genInfo("===========================================================")
        sp = self.sps[0]
        appliancePostBySp(RestURL.LOGGING_REMOTE, [], sp)
        pass_flag = 0
        max_remote_logging = []
        self.step.genInfo("====================================================================================================")
        self.step.genStep("Remote Log Receivers: Verify that the User should be able to configure max number of remote log receivers is 8")
        self.step.genInfo("====================================================================================================")

        init_ip = [(lab_credentials.get('ip_1095')),(lab_credentials.get('ip_2422')),(lab_credentials.get('ip_2447')),(lab_credentials.get('ip_2473')),(lab_credentials.get('ip_2513')),(lab_credentials.get('ip_2583')),(lab_credentials.get('ip_2607')),(lab_credentials.get('ip_2619'))]
        cli_sev=['none','emerg','alert','crit','err','warning','notice','info']

        for i in range(0,8):
            remote_logging = copy.deepcopy(self.remote_logging)
            remote_logging['ip'] = init_ip[i]
            remote_logging['self']['min_severity'] = self.drive_data['logging_severity_level'][i]
            remote_logging['self']['protocol'] = "TCP"
            remote_logging['self']['port'] = self.drive_data['tcp_ports'][0]
            max_remote_logging.append(remote_logging)
        self.step.genInfo(max_remote_logging)

        ret = appliancePostBySp(RestURL.LOGGING_REMOTE,max_remote_logging, sp)
        rem_log = applianceGetBySp(RestURL.LOGGING_REMOTE,sp)
        assert_true(len(rem_log) == 8)

        self.step.genInfo("=========================================================================")
        self.step.genStep("Logging: all the configured values should reflect in CLI.   (show logging)")
        self.step.genInfo("=========================================================================")

        sh_logg_op= self.spsessions[0].execute('show logging')
        self.step.genInfo(sh_logg_op)
        rem_ip = re.findall('Remote syslog receiver: (.*)\s+\(log level: (.*)\)',sh_logg_op)
        for i in range(0,8):
            self.step.genInfo('rem ip %s, init_ip %s'%(rem_ip[i][0],init_ip[i]))
            assert_equal(rem_ip[i][0],init_ip[i])
            self.step.genInfo('cli sev %s, actual %s' % (cli_sev[i], rem_ip[i][1]))
            assert_true(cli_sev[i] in rem_ip[i][1])

        self.step.genStep("Remote Log Receivers: Add 9th remote log server, it should fail")
        try:
            self.step.genInfo('Adding 9th server')
            max_remote_logging.append(self.remote_logging)
            self.step.genInfo(self.remote_logging)
            ret = appliancePostBySp(RestURL.LOGGING_REMOTE, max_remote_logging, sp)
            self.step.genInfo(ret)
        except:
            pass_flag = 1
            self.step.genInfo('Max 8 servers is already configured')
        assert_true(pass_flag)

