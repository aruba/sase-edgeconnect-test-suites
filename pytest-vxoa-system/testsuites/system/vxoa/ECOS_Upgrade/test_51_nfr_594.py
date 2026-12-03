import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test51_nfr_594,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_3_4_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0425') + "_96694"), reason='Test disabled for this version')
]
class test51_nfr_594(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Append BGP Communities


    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []

    def check_alarm_and_exit_if_excessive(self):
        """
        Check the alarm and exit if the description matches the target text.
        """
        for i in range(5):
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration1  -- vti25
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration2   --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration3   -- vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration4  --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration6  -lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)

            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration1  -- vti25
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration2   --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration3   -- vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration4  --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration6  -lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)

            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration1  -- vti25
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration2   --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration3   -- vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration4  --lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(30)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[2]['vr_sess'].execute(self.cmd_0)  # iteration6  -lan2
            self.vrs[1]['vr_sess'].execute(self.cmd_1)
            time.sleep(15)
            self.vrs[1]['vr_sess'].execute(self.cmd_0)  # iteration5  --vti25
            self.vrs[2]['vr_sess'].execute(self.cmd_1)
            output = applianceGetBySp(RestURL.ALARM, self.sps[0])
            description = output['outstanding'][0]['description']
            self.step.genStep("Expecting Alarm output as Excessive route advertisement updates detected: %s" % description)

            if description != "Excessive route advertisement updates detected":
                continue
            else:
                self.step.genStep("Alarm Excessive route advertisement updates detected")
                break
        self.step.genStep("verifying alarm")
        output = applianceGetBySp(RestURL.ALARM, self.sps[0])
        assert_true(output['outstanding'][0]['description'] == "Excessive route advertisement updates detected")


    def test51_nfr_594(self):
        self.sps_name = ['ecva1','ecva2']
        self.vrs_name = ['VR3','VR2','VR9']
        self.init()
        self.allspsessions[0].execute("_spsshell")
        self.step.genStep('verify  for BGP Update received from peer in  /var/log/messages')
        self.step.genStep("Disable and Enable bgp communities in ecva1")
        disable_bgp = {
            "asn": 136,
            "enable": False,
            "enable_gms_marked": False,
            "graceful_restart_en": False,
            "log_nbr_msgs": True,
            "max_restart_time": 120,
            "remote_as_path_advertise": False,
            "rtr_id": (lab_credentials.get('ip_0013')),
            "stale_path_time": 150
        }
        appliancePostBySp(RestURL.BGP_CONFIG, disable_bgp, self.sps[0])

        time.sleep(30)

        Enable_bgp = {
            "asn": 136,
            "enable": True,
            "enable_gms_marked": False,
            "graceful_restart_en": False,
            "log_nbr_msgs": True,
            "max_restart_time": 120,
            "remote_as_path_advertise": False,
            "rtr_id": (lab_credentials.get('ip_0013')),
            "stale_path_time": 150
        }
        appliancePostBySp(RestURL.BGP_CONFIG, Enable_bgp, self.sps[0])
        output = self.allspsessions[0].execute("tail -f /var/log/messages | grep 'BGP Update received from peer'")
        assert_true("BGP Update received from peer" in output)
        self.allspsessions[0].execute("killall -9 tail")

        self.step.genStep("Verify LS ID’s with type Opaque area in ecva2.")
        output = self.allspsessions[1].execute("sh ospf lsdb")
        assert_true("Opaque Area" in output)

        self.step.genStep("Verify that there is an alarm raised Excessive route advertisement updates detected.")
        self.cmd_0 = ("ip route " + lab_credentials.get('ip_2826') + " 255.255.255.255 " + lab_credentials.get('ip_1991'))
        self.cmd_1 = ("no ip route " + lab_credentials.get('ip_2826') + " 255.255.255.255 " + lab_credentials.get('ip_1991'))
        self.vrs[1]['vr_sess'].execute("config t")
        self.vrs[2]['vr_sess'].execute("config t")
        self.vrs[1]['vr_sess'].execute(self.cmd_1)
        self.vrs[2]['vr_sess'].execute(self.cmd_1)
        self.check_alarm_and_exit_if_excessive()
        self.step.genStep("verifying alarm")
        output = applianceGetBySp(RestURL.ALARM, self.sps[0])
        assert_true(output['outstanding'][0]['description'] == "Excessive route advertisement updates detected")



    def tearDown(self):
        pass
