import lab_credentials
import logging
import random
import re

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_zscaler_orchestration_temp import SystemZscalerOrchTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemZscalerSessionAffinityTemp(SystemZscalerOrchTemp, SystemVxoaVRFTemp, object):
    """
    This is a template for zscaler Session Affinity testcases.
    author: Daneswari
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        testbedname = os.environ['PYUNIT_TESTBED']
        self.sp1 = self.sps[0]
        if testbedname == "SQA4_AUTO_Zscaler":
            self.sp2 = self.sps[2]
        elif testbedname == "sqa5-zscaler":
            self.sp2 = self.sps[1]
        try:
            self.all_segments = self.drive_data['all_segments']
            self.traffic_src1 = self.drive_data['traffic_src'][0]
            self.traffic_src2 = self.drive_data['traffic_src'][1]
            self.traffic_src3 = self.drive_data['traffic_src'][2]
            self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
            self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
            self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
            self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
            self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
            self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
            self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
            self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
            self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
            self.app_location = self.drive_data["app_location"]
            self.url1 = "https://" + self.flow_dst_ip1
            self.url2 = "https://" + self.flow_dst_ip2
            self.url3 = "https://" + self.flow_dst_ip3
            self.url4 = "https://" + self.flow_dst_ip4
            self.url5 = "https://" + self.flow_dst_ip5
            self.url6 = "https://" + self.flow_dst_ip6
            self.HA_apps = self.drive_data['HA_appliances']
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
            self.zs_appls = self.drive_data['zscaler_appliances']
            self.ports = self.drive_data['ports']
            self.loopback_orch = self.drive_data["loopback_orch"]
            self.loopback_orch_pool = self.loopback_orch[0]
            self.loopback_orch_label = self.loopback_orch[1]
            self.zscaler_subscription = self.drive_data["zscaler_subscription"]
            self.zscaler_cloud =  self.zscaler_subscription[0]
            self.zscaler_username = self.zscaler_subscription[1]
            self.zscaler_password = self.zscaler_subscription[2]
            self.zscaler_partnerkey = self.zscaler_subscription[3]
            self.zscaler_domain = self.zscaler_subscription[4]
            self.zscaler_polling_interval = self.zscaler_subscription[5]
            self.zscaler_primary_labels = self.drive_data["zscaler_primary_labels"]
            self.zscaler_backup_labels = self.drive_data["zscaler_backup_labels"]
            if self.zscaler_backup_labels == ['']:
                self.zscaler_backup_labels = []
            self.location_subnets = self.drive_data["location_subnets"]
            self.tgs_name = [self.traffic_src1, self.traffic_src2]
            if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
            self.all_src_sess = []
            self.all_dst_sess = []
            self.src_sess1 = self.tgs[0]['tgsess']
            self.all_src_sess.append(self.src_sess1)
            self.src_sess2 = self.tgs[1]['tgsess']
            self.all_src_sess.append(self.src_sess2)
            self.src_ip=None
            self.dst_ip=None
            self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
            self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
            self.beyond9114 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0406')))
            self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
            self.gms_beyond960 = compareGMSVersion('9.6.0')
            self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
            self.delayloss_int = self.drive_data["delay_loss_ints"]
            self.init()  # Testcase specific init will override this
            #2410 E CamelBack Rd,Phoenix,Arizona,85016,US
        except Exception as e:
            self.step.genInfo(f"Exception in Setup.. {e}")
            self.init()
        self.gateway_options = None
        self.step.genInfo("Completed Initial setup")

    def sendTraffic(self, dst_ip="", src_sess=""):
        if dst_ip == "":
            dst_ip = self.tga_eth1
        if src_sess == "":
            src_sess = self.src_sess1
        self.step.genStep("Send traffic to %s" % dst_ip)
        src_sess.execute('nohup ping %s &' % dst_ip)
        time.sleep(10)


    def remove_zscaler_label(self):
        data = {
            "interfaces": [
                [],
                [],
                []
            ],
            "tunnelSetting": {
                "admin": "up",
                "mode": "ipsec_ip",
                "autoMaxBandwidthEnabled": True,
                "presharedKey": "",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "ufqdn",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": 1,
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifebytes": 0,
                "lifetime": 480,
                "pfs": False,
                "pfsgroup": "14"
            },
            "locationSetting": {
                "authRequired": False,
                "sslScanEnabled": False,
                "xffForwardEnabled": False,
                "ofwEnabled": False
            }
        }
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION, data)
        time.sleep(120)  # waiting for config to get pushed
        self.step.genInfo("Zscaler interfaces are removed")

    def change_session_affinity_timout(self, timeout_min=2):
        data = {
            "sessionAffinityTimeout" : str(timeout_min)
        }
        putGmsRestSession(GmsRestURL.SESSION_AFFINITY_TIMEOUT, data)
        #self.spsessions[0].execute(f"internal set modify - /cn/tunneld/overlay/common/config/inet_policy_affinity_ageout value uint32 {timeout_min}")
        #This will get overwritten by the GMS config again so no use with command
        self.step.genInfo(f"Session affinity timeout changed to {timeout_min} minutes")
        time.sleep(90)  # waiting for config to get pushed


    def verify_tunbugnot1(self, session_affinity_timeout=1):
        """Verify tunnbug not1 respoce"""
        self.step.genStep("Verify session affinity is enabled")
        tunbug_res = self.spsessions[0].execute("tunbug not1")
        assert_true("Session affinity Enabled" in tunbug_res, "Session Affinity is not enabled")
        assert_true(f"Session-ageout {session_affinity_timeout * 60} seconds" in tunbug_res,
                    "Session Affinity timeout mismatch")
    def tearDown_case(self):
        self.src_sess1.execute("killall -9 ping")
        self.src_sess1.execute("killall -9 curl")
        self.src_sess1.execute("killall -9 nslookup")
