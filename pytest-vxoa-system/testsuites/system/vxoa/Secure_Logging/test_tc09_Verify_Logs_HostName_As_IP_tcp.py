import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc09_Verify_Logs_HostName_As_IP_tcp
]
class Test_tc09_Verify_Logs_HostName_As_IP_tcp(systemVxoaSecureLoggingTemp, TestCase):

    """
    VXOA-xxxx: test_tc09_Verify_Logs_HostName_As_IP_tcp
    author: ddaneswari
    CFDs: TE-1277 and VXOA-73766
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Steps:
    1. Configure syslog sever on tga with port tcp.
    2. Configure appliance side with syslog server ip as tga's hostname
    3. do some configuration like enable vrf, add segments to get some logs on appliance
    4. Verify logs on tga. Should be able to send logs to tga.
    """

    def init(self):
        assert_true(self.beyond9420, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9420, "Feature not supported in this version, exiting")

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
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        self.gms_beyond_9420 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.4.2')

        self.init()
        self.tg_names = ['tga','tgb','tgc','tgd']
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')

        self.remoteserverIP = self.drive_data['remoteserverIp']
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.sp1wan0 = self.tb_para["ecva-wan0-ip"]
        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.wanem1_eth1 = self.tb_para["wanem-eth1"]
        self.wanemsessions = createWanemCliSession()
        self.tga_hostname = self.drive_data['remote_server_hostname'][0]
        self.remote_logging = [{
            "ip": self.tga_hostname,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['tcp_ports'][0],
                "protocol": self.drive_data['protocol'][1],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
          }]
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.all_segments=self.drive_data['all_segments']
        self.lanInterfaceName = ["lan0, lan1"]


    def test_tc09_Verify_Logs_HostName_As_IP_tcp(self):
        self.systemVxoaSecureLoggingTemp()
        self.edit_appliance_hostfile(self.spsessions[0], f"{self.tgaeth1} {self.tga_hostname}")
        sp = self.sps[0]

        self.step.genInfo("Change the port from default port to non default port %s" %
                          self.drive_data['tcp_ports'][0])
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['tcp_ports'][0])
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        if self.beyond9010:
            self.__enableSubnetSharingAndAddLocal()
            self.init()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            self.enableSubnetSharing_vrf(sps=self.sps)

        self.step.genInfo("=========================================================================================")
        self.step.genInfo("Verify the logs on the remote server when segment enabled on the fly with source interface part of default vrf")
        self.step.genInfo("=========================================================================================")
        time.sleep(90)
        self.verifylogging(session=self.tgs[0]['tgsess'])

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list([appliancePostByIndex(RestURL.SYSTEM, subents, x) for x in self.indexes])