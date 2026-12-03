import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_IPSLA_CFD
]
class TestIPSLACFD(SystemVxoaTemp, SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-60627: CFD-TE-826/VXOA-55497 When IPSLA is failed to install, the respective IPSLA alarm is continuosly getting raised 
     CFD:TE-816:VXOA-57056:Incomplete IPSLA rules configuration causes unnecessary chatter between iptrackd and mgmtd 
     author: jkumar
     Features Covered: IPSLA, IPtrackd.ERR, IPSLA Alarm.

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.traffic_endpoints = self.drive_data['traffic_endpoints']
        self.flowips = self.drive_data["flow_ips"]
        self.localtg1sess = createSpecificTgInfos([self.traffic_endpoints[0]], 'full')[0]["tgsess"]
        self.app_sess = ApplianceSession(self.sp1)
        self.ipslamanager="MGR_ip-monitor_1"
        self.gms_rest = GmsRest()

        self.ipsladata= {
            self.ipslamanager: {
                    "operation": {
                      "OPR_ip-monitor_2": {
                        "type": "ip-monitor",
                        "ip-monitor-ip": "www.cnn.com",
                        "ka": "1",
                        "sample-int": "300",
                        "up-thresh": "3",
                        "dn-thresh": "30",
                        "loss-up-thresh": "0",
                        "loss-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "rtt-dn-thresh": "0",
                        "port-label": "INET1",
                        "metric-combination": "metric-or"
                      }
                    },
                    "upAction": "def-alarm",
                    "downAction": "alarm",
                    "enable": "true",
                    "comment": "",
                    "interval": "30",
                    "gms_marked": "false"
            }
        }

        self.ipsladata1 = {
            self.ipslamanager: {
                "operation": {
                    "OPR_ip-monitor_2": {
                        "type": "ip-monitor",
                        "ip-monitor-ip": "www.cnn.com",
                        "ka": "1",
                        "sample-int": "300",
                        "up-thresh": "3",
                        "dn-thresh": "30",
                        "loss-up-thresh": "0",
                        "loss-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "rtt-dn-thresh": "0",
                        "port-label": "INET2",
                        "metric-combination": "metric-or"
                    }
                },
                "upAction": "def-alarm",
                "downAction": "alarm",
                "enable": "true",
                "comment": "",
                "interval": "30",
                "gms_marked": "false"
            }
        }



    def init(self):
        pass

    def __check_no_error_in_App_logs(self):
        lines=[]
        self.app_sess.execute("_spsshell")
        time.sleep(120)
        self.step.genInfo('---Verify there in no continous iptrackd.ERR---')
        out = self.app_sess.execute("grep iptrackd.ERR /var/log/messages")
        lines.append(out.splitlines())
        if len(lines) <= 3:
            return True
        else:
            return False

    def __getIPTrackingStatus(self, multiple=False):
        sess = self.app_sess
        if not multiple:
            response = sess.execute("show ip-tracking manager")
            lines = response.splitlines()
            status = {}
            for line in lines:
                if ":" in line:
                    fields_array = line.split(':')
                    status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

            return status
        else:
            response = sess.execute("show ip-tracking manager")
            lines = response.splitlines()
            ipsla_status = {}
            for line in lines:
                if "Manager" in line:
                    ipsla = line.split()[1].strip()
                if "Oper Status" in line:
                    status = ''.join(line.split(':')[1:]).strip()
                    ipsla_status[ipsla] = status
            return ipsla_status

    def __configIPSLAForPing(self, sp=None, ipsladata=None):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def test_cfd_ipsla(self):
        self.createBIO()
        self.applyBIO(sps=[self.sp1, self.sp2])
        self.app_sess.execute("ip-tracking manager MGR_ip-monitor_8 attributes operation=OPR_ip-monitor_9;up-action=def-alarm;dn-action=alarm;interval=30")
        self.app_sess.execute("ip-tracking operation OPR_ip-monitor_9 attributes type=ip-monitor;ip-monitor-ip="+self.flowips[1]+";ka=1;sample-int=300;up-thresh=3;dn-thresh=30;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;tunnel-name=to_autovrf-ecvc_INET1-INET1;src-port-name=wan0;metric-combination=metric-or")
        time.sleep(60)
        self.step.genStep('Check for IPSLA status and clear the log files,remove the overlay and check for occurance of the iptrackd.ERR')
        status_dict=self.__getIPTrackingStatus(multiple=True)
        assert_equal(status_dict["MGR_ip-monitor_8"],"Up")
        self.app_sess.execute("logging files rotation force")
        self.gmsrest.removeApplyOverlay()
        assert_true(self.__check_no_error_in_App_logs())
        self.app_sess.execute("cli")
        self.app_sess.execute("en")
        self.app_sess.execute("conf t")
        self.applyBIO(sps=[self.sp1, self.sp2])
        time.sleep(60)
        status_dict = self.__getIPTrackingStatus(multiple=True)
        assert_equal(status_dict["MGR_ip-monitor_8"], "Up")
        self.app_sess.execute("no ip-tracking manager MGR_ip-monitor_8")
        self.removeBIO()
        # Veify TE-826
        self.__configIPSLAForPing(sp=self.sps[0], ipsladata=self.ipsladata)
        time.sleep(60)
        assert_true("Up", self.__getIPTrackingStatus())
        self.step.genStep('Modify IP SLA rule for Ping monitor on appliance with the interface label not in the deployment page')
        self.__configIPSLAForPing(sp=self.sps[0], ipsladata=self.ipsladata1)
        time.sleep(30)
        self.checkalarm(sp=self.sps[0], name="IP SLA monitor not installed", severity="WARNING", expected_alarm=1)
        self.deleteIPSLARule(manager=self.ipslamanager,sp=self.sps[0])
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance with the interface label not in the deployment page')
        self.__configIPSLAForPing(sp=self.sps[0], ipsladata=self.ipsladata1)
        time.sleep(60)
        self.checkalarm(sp=self.sps[0], name="IP SLA monitor not installed", severity="WARNING", expected_alarm=1)
        self.deleteIPSLARule(manager=self.ipslamanager, sp=self.sps[0])

    def tearDown(self):
        try:
            self.app_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
