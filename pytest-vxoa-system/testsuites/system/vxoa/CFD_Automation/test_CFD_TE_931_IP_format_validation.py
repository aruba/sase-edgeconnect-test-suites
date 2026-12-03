import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_931_IP_format_validation
]
class TestIPFormatCFD(SystemVxoaTemp, TestCase):
    """
    VXOA-62173: CFD:TE-931 ACL/policy maps match string validation
    author: jkumar
    Features Covered: IP Address format validation.
    Supported version:<redacted-ip>,,<redacted-ip>
    Category/group:Input validation

    Steps:
    1. configuring Invalid IPv4/v6 format in ACL/Map should raise alarm and message in /var/log/messages.
    2. Verify Alarm and entry in /var/log/messages.

   

    """

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.nepks = [self.getApplianceID(self.sp1['name'])]
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.app_sess = ApplianceSession(self.sp1)
        self.gms_rest = GmsRest()
        self.ipv4_acl_name = "test_ipv4_format"
        self.ipv6_acl_name = "test_ipv6_format"
        self.pattern_on_messages = "ACL rule has invalid syntax"
        self.ipv4_acl = {
            "data": {
            self.ipv4_acl_name: {

                "entry": {
                    "11": {
                        "self": 11,
                        "comment": "",
                        "gms_marked": False,
                        "permit": True,
                        "either_ip": ("1.1-8.1-5.1/24|" + lab_credentials.get('ip_0120') + "/32")
                    }
                }
            }
        }}
        self.ipv6_acl={
          "data": {
                    self.ipv6_acl_name: {
                        "entry": {
                                    "21": {
                                    "self": 21,
                                    "comment": "",
                                    "gms_marked": False,
                                    "permit": True,
                                    "either_ip": "*:1e1a:7f98:1205:1111-ffff:2222:3333-ffff:*/128"
                                  }
                        }
                    }
                }
        }

    def init(self):
        pass

    def __check_for_alert_in_App_logs(self):
        time.sleep(5)
        self.step.genInfo('---Verify there is Alert in messages---')
        out = self.app_sess.execute("grep mgmtd.ALERT /var/log/messages")
        #lines.append(out.splitlines())
        logger.info(out)
        if self.pattern_on_messages in out:
            return True
        else:
            return False

    def __config_acl_with_ip(self, sp=None, data=None):
        self.step.genStep('Add ACL with invalid format on appliance.')
        appliancePostBySp(RestURL.ACLS,data,sp)

    def __checkalarm(self, sp=None, name=None, severity=None, expected_alarm=None):
        self.step.genStep("Check Alarm")
        appliance_id = self.gms_rest.getAppliancesNepk(sp['name'])
        alarms_detail = self.gms_rest.getApplianceAlarmById(appliance_id)
        alarm_count = 0
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if (alarm['name'] == name) and (alarm['severity'] == severity):
                alarm_count += 1
                break
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")
        return alarm["sequenceId"]

    def __delete_alarm_from_sp(self,seq_id =None,sp=None):
        data = {

              "sequenceIds": seq_id

            }
        appliancePostBySp(RestURL.ALARM+"/clearance", data, sp)



    def test_CFD_TE_931_IP_format_validation(self):
        self.app_sess.execute("logging files rotation force")
        applianceCliToShell(self.app_sess)
        self.step.genInfo("config the invalid IPv4 on ACL and check the Alarm and messages.")
        self.__config_acl_with_ip(sp=self.sps[0],data = self.ipv4_acl)
        time.sleep(20)
        self.sequenceId_1 = self.__checkalarm(sp=self.sps[0], name="ACL rule has invalid syntax", severity="MAJOR", expected_alarm=1)
        self.__check_for_alert_in_App_logs()
        applianceRestDeleteBySp(RestURL.ACLS + "/"+self.ipv4_acl_name, self.sps[0])
        self.__delete_alarm_from_sp(seq_id= [self.sequenceId_1], sp=self.sps[0])

        applianceShellToCli(self.app_sess)
        self.app_sess.execute("logging files rotation force")
        applianceCliToShell(self.app_sess)

        self.step.genInfo("config the invalid IPv6 and check the Alarm and messages.")
        self.__config_acl_with_ip(sp=self.sps[0], data=self.ipv6_acl)
        time.sleep(20)
        self.sequenceId_2 = self.__checkalarm(sp=self.sps[0], name="ACL rule has invalid syntax", severity="MAJOR",
                                            expected_alarm=1)
        self.__check_for_alert_in_App_logs()
        applianceRestDeleteBySp(RestURL.ACLS+"/"+self.ipv6_acl_name, self.sps[0])
        self.__delete_alarm_from_sp(seq_id=[self.sequenceId_2], sp=self.sps[0])

    def tearDown(self):
        try:
            self.step.genInfo("clear the alarm manually")
            applianceRestDeleteBySp(RestURL.ACLS+"/"+self.ipv4_acl_name,self.sps[0])
            applianceRestDeleteBySp(RestURL.ACLS + "/" + self.ipv6_acl_name, self.sps[0])
            self.__delete_alarm_from_sp(seq_id=[self.sequenceId_1,self.sequenceId_2], sp=self.sps[0])
            self.app_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
