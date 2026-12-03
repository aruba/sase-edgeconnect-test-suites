import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc07_Verify_Logs_When_Server_Reachable_via_Tunnel
]
class Test_tc07_Verify_Logs_When_Server_Reacable_via_Tunnel(systemVxoaSecureLoggingTemp, TestCase):
    """
    VXOA-63867: test_tc07_Verify_Logs_When_Server_Reachable_via_Tunnel
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Verification of logs on the remote server when Servers are reachable via SP tunnel across other appliances.
    2. VRF: Verification of logs on the remote server when server is part of non default vrf and applinace is part of default vrf
    3. Verification of logs on the remote server when appliances are rebooted while shipping the logs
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
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')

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
        self.wanem1_eth2 = self.tb_para["wanem-eth2"]
        self.prefix = ".0/24"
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
        self.acl_name = "test_Log"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        # Overlay
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.wan_interface = "wan0"
        self.next_hop = self.wanem1_eth2
        #self.step.genStep('Push labels')
        #self.gmsrest.pushLabels()


    def test_tc07_Verify_Logs_When_Server_Reachable_via_Tunnel(self):

        self.systemVxoaSecureLoggingTemp()
        self.configOverlayManagerProperties()
        self.configACL()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.createOverlay()
        sp = self.sps[1]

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

        #sp = self.sps[1]
        server_ip_subnet = '.'.join(re.split(r'\.', self.tgaeth1)[0:3]) + self.prefix
        client_ip_subnet = '.'.join(re.split(r'\.', self.wanem1_eth2)[0:3]) + self.prefix

        self.step.genInfo("Verification of logs on the remote server when Servers are reachable via SP tunnel across other appliances.")
        time.sleep(180)
        self.verifylogging(session=self.tgs[0]['tgsess'],sp=sp)

        self.step.genInfo("verify the logs when remote server is part of non-default vrf and appliance on default vrf")
        self.seg_id = self.get_segment_id(segment="Red")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)

        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=server_ip_subnet)
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=client_ip_subnet)
        self.addSecurityPolicy_vrf(src_segment="Default", dst_segment="Red",logging="enable")
        self.addSecurityPolicy_vrf(src_segment="Red", dst_segment="Default",logging="enable")
        time.sleep(180)
        self.verifylogging(session=self.tgs[0]['tgsess'],sp=sp)
        self.step.genInfo("==========================================================================================")
        self.step.genInfo("Verification of logs on the remote server when appliances are rebooted while shipping the logs")
        self.step.genInfo("==========================================================================================")
        self.rebootAppliances()
        time.sleep(90)
        self.verifylogging(session=self.tgs[0]['tgsess'],sp=sp)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list([appliancePostByIndex(RestURL.SYSTEM, subents, x) for x in self.indexes])

