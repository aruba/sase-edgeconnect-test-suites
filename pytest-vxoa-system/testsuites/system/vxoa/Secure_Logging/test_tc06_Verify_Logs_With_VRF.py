import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc06_Verify_Logs_With_VRF
]
class Test_tc06_Verify_Logs_With_VRF(systemVxoaSecureLoggingTemp, TestCase):
    """
    VXOA-63866: test_tc06_Verify_Logs_With_VRF
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. VRF : Verification of logs on the remote server when segment enable/disable on the fly.
    2. VRF : Verification of logs on the remote server when source interface is part of default vrf.
    3. VRF : Verification of logs on the remote server when source interface  is part of non-default vrf.
    4. VRF : Verification of logs on the remote server when vrf changed for source interface (ex. VRFX TO VRFY)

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
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.sp1wan0 = self.tb_para["ecva-wan0-ip"]
        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.wanem1_eth1 = self.tb_para["wanem-eth1"]
        self.wanemsessions = createWanemCliSession()
        self.remote_logging = [{
            "ip": self.tgaeth1,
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

    def test_tc06_Verify_Logs_With_VRF(self):
        self.systemVxoaSecureLoggingTemp()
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

        self.verifylogging(session=self.tgs[0]['tgsess'])
        self.step.genInfo("=========================================================================================")
        self.step.genInfo("Verify the logs on the remote server when source interface is part of non-default vrf")
        self.step.genInfo("=========================================================================================")

        self.seg_id = self.get_segment_id(segment="Red")
        self.Update_vrf_deployment(self.sps[0], self.lanInterfaceName, self.seg_id)
        time.sleep(10)
        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = self.lanInterfaceName
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])
        self.verifylogging(session=self.tgs[0]['tgsess'])

        self.step.genInfo("=========================================================================================")
        self.step.genInfo("Verify the logs on the remote server when source interface is moved from one to another non-default vrf")
        self.step.genInfo("=========================================================================================")

        self.seg_id = self.get_segment_id(segment="Green")
        self.Update_vrf_deployment(self.sps[0], self.lanInterfaceName, self.seg_id)
        time.sleep(10)
        self.verifylogging(session=self.tgs[0]['tgsess'])

        self.step.genInfo("=====================================================================")
        self.step.genInfo("Verify the logs on the remote server when segment disabled on the fly")
        self.step.genInfo("=====================================================================")
        self.step.genStep("Disable VRF")
        self.delete_segments()
        self.disable_vrf()
        time.sleep(10)
        self.verifylogging(session=self.tgs[0]['tgsess'])

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list([appliancePostByIndex(RestURL.SYSTEM, subents, x) for x in self.indexes])

