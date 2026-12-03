import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc05_Verify_Logs_With_On_The_Fly_Changes
]
class Test_tc05_Verify_Logs_With_On_The_Fly_Changes(systemVxoaSecureLoggingTemp, TestCase):

    """
    VXOA-63865: test_tc05_Verify_Logs_With_On_The_Fly_Changes
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Verify the logs on the remote server after modifying the protocol config on the fly
    2. Verify the logs on the remote server after modifying the port config on the fly
    3. Verify the logs on the remote server after modifying the severity config on the fly
    4. Verification of logs on the remote server when source interface flap
    5. Verification of logs on the remote server when Servers are reachable on LAN interfaces
    6. Verification of logs on the remote server when Servers are reachable on WAN interfaces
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
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.0')
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.2.0')

        self.init()
        self.tg_names = ['tga','tgb','tgc','tgd']
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')
        self.sp1wan0 = self.tb_para["ecva-wan0-ip"]
        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.wanem1_eth1 = self.tb_para["wanem-eth1"]
        self.wanemsessions = createWanemCliSession()
        self.remoteserverIP = self.tgaeth1
        self.remote_logging = [{
            "ip": self.tgaeth1,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][0],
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



    def test_tc05_Verify_Logs_With_On_The_Fly_Changes(self):
        self.systemVxoaSecureLoggingTemp()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(30)
        sp = self.sps[0]
        self.step.genInfo("=========================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as UDP with default port %s' %self.drive_data['default_port'][0])
        self.step.genInfo("=========================================================================================")
        self.configPortOnServer(protocol="udp",sess=self.tgs[0]['tgsess'], port=self.drive_data['default_port'][0])
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'],log_enable=False)
        self.step.genInfo("Clear logs")
        self.clearLogs()

        self.step.genInfo("============================")
        self.step.genInfo("Change the protocol to TCP")
        self.step.genInfo("============================")

        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP with default port %s' %
                          self.drive_data['default_port'][0])
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['default_port'][0])
        self.remote_logging[0]["self"]["protocol"]=self.drive_data['protocol'][1]
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'],log_enable=False)
        self.step.genInfo("Clear logs")
        self.clearLogs()

        self.step.genInfo("=========================================================================================")
        self.step.genInfo("Change the port from default port to non default port %s" %self.drive_data['udp_ports'][0])
        self.step.genInfo("=========================================================================================")

        self.configPortOnServer(protocol="udp",sess=self.tgs[0]['tgsess'], port=self.drive_data['udp_ports'][0])
        self.remote_logging[0]["self"]["port"] = self.drive_data['udp_ports'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][0]
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'],log_enable=False)
        self.step.genInfo("Clear logs")
        self.clearLogs()

        self.step.genInfo("=========================================================================================")
        self.step.genInfo("Change the port from default port to non default port %s" %self.drive_data['tcp_ports'][0])
        self.step.genInfo("=========================================================================================")

        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['tcp_ports'][0])
        self.remote_logging[0]["self"]["port"] = self.drive_data['tcp_ports'][0]
        self.remote_logging[0]["self"]["protocol"] = self.drive_data['protocol'][1]

        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'],log_enable=False)
        self.step.genInfo("Clear logs")
        self.clearLogs()

        self.step.genInfo("===========================================")
        self.step.genInfo("Change the severity level from None to Info")
        self.step.genInfo("===========================================")

        self.remote_logging[0]["self"]["min_severity"] = self.drive_data['logging_severity_level'][7]
        self.remote_logging[0]["ip"] = self.tgaeth1
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'])

        self.step.genInfo("=======================================================================================")
        self.step.genInfo("Verification of logs on the remote server when Servers are reachable on LAN interfaces ")
        self.step.genInfo("=======================================================================================")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("interface lan0 shut")
        self.clearLogs()
        time.sleep(10)
        self.step.genInfo("====================================================================")
        self.step.genInfo("Verification of logs on the remote server when source interface flap")
        self.step.genInfo("====================================================================")
        self.verifylogging(session=self.tgs[0]['tgsess'],log_enable=False)
        self.spsessions[0].execute("no interface lan0 shut")
        self.spsessions[0].execute("exit")
        time.sleep(120)
        self.verifylogging(session=self.tgs[0]['tgsess'])

        self.step.genInfo("=======================================================================================")
        self.step.genInfo("Verification of logs on the remote server when Servers are reachable on WAN interfaces ")
        self.step.genInfo("=======================================================================================")

        second_server=copy.deepcopy(self.remote_logging[0])
        self.remote_logging.append(second_server)
        self.remote_logging[1]["ip"]=self.wanem1_eth1
        self.remote_logging[1]["self"]["port"] = self.drive_data['udp_ports'][0]
        self.remote_logging[1]["self"]["protocol"] = self.drive_data['protocol'][0]
        self.configPortOnServer(sess=self.wanemsessions,protocol="udp", port=self.drive_data['udp_ports'][0])
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(20)
        self.verifylogging(session=self.wanemsessions)







