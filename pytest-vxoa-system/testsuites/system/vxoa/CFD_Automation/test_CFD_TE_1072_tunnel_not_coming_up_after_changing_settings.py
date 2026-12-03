import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsdatabase import setGeoLocation
from api.common.cli_dependency import *
import re
import time
from datetime import datetime
import pytz
from retry import retry


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_1072_tunnel_not_coming_up_after_changing_settings
]
class TestCFDTE1072TunnelNotComingUpAfterSettingsChange(SystemVxoaTemp, TestCase):
    """
    VXOA-:Test case for CFD TE-1072/VXOA-68019
    author: jkumar
    Supported version: VXOA <redacted-ip> <redacted-ip>

    Feature: Tunnel settings.
    Description : Tunnels not came up after changing tunnel settings.
      steps:
     Prerequisite:

        a. Appliance must have a minimum of two labels(MPLS and INET).
        b. Minimum 2 IPsec UDP tunnels should be formed.
        c. Traffic should be running continuously when the test is performed.

        Steps to Repro:

        1.Under Configuration Tab >> Security >> IPsec Key Rotation >> SD-WAN IPsec Pre-shared Key Rotation >> Modify the time
        2.Once IPsec Pre-shared Key Rotation Job is done.
        3.Modify tunnel setting. In our case, we change DSCP from “BE” to “CS4” and retry count to 10.
        4.After Orchestration is completed, Either one or both tunnels would go down. >> Issue will be replicated/

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.drive_data_VXOA = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        # self.HA_appliances = self.drive_data_VXOA['HA_appliances']
        self.traffic_endpoints = self.drive_data_VXOA['traffic_endpoints']
        self.ports = ["8000"]
        self.tgs = self.drive_data_VXOA['traffic_endpoints']
        self.dep_label_ids = ['1', '2']
        self.flow_ips = self.drive_data_VXOA['flow_ips']
        #self.sps = map(lambda x: ApMgmGlobals.getApplianceByIndex(x), self.HA_appliances)
    def config_to_rotate_ipsec_key(self):
        t = time.time()
        starts_from = str(t).split(".")[0]
        pst_date_time= datetime.now(pytz.timezone('US/Pacific'))
        pst_time = str(pst_date_time).split(" ")[1].split(":")
        hour = pst_time[0]
        min = str(int(pst_time[1])+3)
        self.step.genStep("hr:%s min:%s" %(hour,min))
        rotate_key={
            "jobCategory": 6,
            "schedule": {
              "recurrence": {
                "daily": {
                  "everyDay": True,
                  "everyWeekDay": False,
                  "occursAt": {
                    "hour": hour,
                    "minute": min
                  }
                }
              },
              "effectiveTime": starts_from
            },
            "config": {},
            "targetAppliance": {
              "nePks": [],
              "groupPks": [
                "0.Network"
              ]
            },
            "enabled": True,
            "description": None
          }
        return rotate_key

    def test_CFD_TE_1072_tunnel_not_coming_up_after_changing_settings(self):
        # self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1="lan1", haint2="lan1", hasubnet="<redacted-ip>/24", mask=30, vlanstart=100,app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])
        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        time.sleep(90)
        self.verifyTunnelsUpCount([self.allspsessions[0]], 3)
        self.verifyTunnelsUpCount([self.allspsessions[2]], 3)
        self.step.genStep("start_traffic")
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], ping=False,
                            src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        self.step.genStep("Rotate ipsec key")
        rotate_key = self.config_to_rotate_ipsec_key()
        putGmsRestSession(GmsRestURL.ScheduledJobs2 % '2', rotate_key)

        self.step.genStep("verify key rotated usng logs")
        self.verify_key_rotation_in_audit_log()
        self.step.genStep("edit dscp anf retrycount")
        self.__edit_tunnel_settings(wan_labelid=self.dep_label_ids[0],retryCount=10,dscp='cs4')
        self.__edit_tunnel_settings(wan_labelid=self.dep_label_ids[1], retryCount=10,dscp='cs4')
        time.sleep(90)
        self.step.genStep("verify tunnel state after changing settings")
        self.verifyTunnelsUpCount([self.allspsessions[0]], 3)
        self.verifyTunnelsUpCount([self.allspsessions[2]], 3)

    @retry(Exception, delay=30, tries=10)
    def verify_key_rotation_in_audit_log(self):
        try:
            AuditLog = self.__getAuditLog(duration=15)
            Name = "Change IPsec pre-shared key"
            flag = 0
            for log in AuditLog:
                if Name == log['name']:
                    flag = 1
            if flag == 1:
                self.step.genInfo("Successfully changed the IPsec pre-shared key")
                assert_true(flag == 1, "IPsec pre-shared key Rotation AuditLog Found")
            else:
                assert_true(False)

        except Exception as e:
            raise e

    def __getAuditLog(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        # for log in result:
        #     self.step.genInfo(log)
        return result

    def __edit_tunnel_settings(self, wan_labelid=None, mode='ipsec_udp', ike_rekey_timer=60, ipsec_rekey_timer=60,
                             pfs_enable=True, exchangeMode="main", ipsec_rekey_lifebytes=0,
                             pfs_group="14", ike_version=1,retryCount=30,ipsecAntiReplayWindow='1024',dscp='be'):
        '''
        This method is used to modify the tunnel settings for wan labels
        eg url: https://<redacted-ip>:443/gms/rest/overlayManagerProperties
        :param mode: tunnel mode of wan label - ipsec/ipsec_dup
        :return: None
        '''
        self.step.genStep("Get tunnel settings for all labels")
        self.tunnel_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.tunnel_settings['settings'][wan_labelid]['retryCount'] = retryCount
        self.tunnel_settings['settings'][wan_labelid]['dscp'] = dscp
        self.step.genStep("Post tunnel settings {} mode, {} ike_timer, {} ipsec_timer, pfs mode {}, exchangeMode {}, lifebytes {}, pfsgroup {}, ikeVersion {} for label_id {}".format(mode, ike_rekey_timer, ipsec_rekey_timer, pfs_enable, exchangeMode, ipsec_rekey_lifebytes, pfs_group, ike_version, wan_labelid))
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.tunnel_settings)
        self.step.genInfo("Waiting for tunnel settings to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Tunnel settings applied successfully to Appliances")

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.abortTraffic()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.__edit_tunnel_settings(wan_labelid=self.dep_label_ids[0])
            self.__edit_tunnel_settings(wan_labelid=self.dep_label_ids[1])
