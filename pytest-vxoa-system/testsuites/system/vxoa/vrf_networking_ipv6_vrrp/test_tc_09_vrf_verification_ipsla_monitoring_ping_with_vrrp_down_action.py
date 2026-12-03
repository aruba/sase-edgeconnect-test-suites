import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_09_vrf_verification_ipsla_monitoring_ping_with_vrrp_down_action,
    pytest.mark.skip()
]
class test_tc_09_vrf_verification_ipsla_monitoring_ping_with_vrrp_down_action(SystemVxoaVrfVRRPIPv6Temp,unittest.TestCase):
    """
    VRRPv3_14
    Verification of IP SLA monitoring PING with VRRP down action
    Note: disbaling this Test case due GMS-23738
    author: Natasha
    """

    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

    def before(self):
        for sp, name in enumerate(self.sp_names):
            self.deleteVRRP(sp)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.vrrp_lan1 = (lab_credentials.get('ip6_0882'))

        # SPs
        self.sp_names = ['keerthik-ecva', 'keerthik-ecvc']
        self.sps = []

        # VRRP Config
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan2",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default",
                    "version": 3
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

        # reset vrrp at teardown
        self.vrrp_reset = 1

        # Overwrite init() to initialize variables
        self.init()

        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]

        # GMS REST
        self.gms_rest = GmsRest()
        # Appliances
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''
        for appliance in self.appliances:
            if 'ecva' in appliance['hostName']:
                self.nepks = appliance['id']

        self.ipsla_data = {"MGR_ip-monitor_2":{"mgrName":"MGR_ip-monitor_2","operation":{"OPR_ip-monitor_3":{"type":"ip-monitor","ip-monitor-ip":(lab_credentials.get('ip6_0880') + " "),
                    "ka":1,"up-thresh":3,"dn-thresh":"10","port-name":"wan0"}},"upAction":"def-vrrp","downAction":{"DN_ACTION_vrrp-prio_4":{"type":"vrrp-prio","port-name":"lan2","dec":"20"}},
                    "enable":True,"enabeStr":"Yes","comment":"","interval":"10","gms_marked":False}}

        self.tgs_name = ['keerthik-tgc']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tgs[0]['datapath_ip'] = (lab_credentials.get('ip6_0880'))

    def verifyTestScenarios(self):

        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecva,ecvc")
        content_ecva = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']
        time.sleep(30)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecva) becomes the master")
        assert_equal(mode_ecva, "master")
        assert_equal(mode_ecvc, "backup")

        self.step.genStep("On ECVa, configure IPSLA with VRRP Monitor")
        self.configpingIPSLA(self.ipsla_data,self.nepks)

        self.step.genStep("Monitor the VRRP page from UP on ECVa and from CLI with show vrrp command")
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)

        self.step.genStep("Shutdown the lan2 interface of ECVa")
        self.shut_interface('lan2', self.spsessions[0])
        time.sleep(60)

        alarms_data = applianceGetBySp("alarm", sp=self.sps[0])['outstanding']
        alarms_data = [x for x in alarms_data if x['source'] == 'lan2:vrid10']
        assert_true('lan2:vrid10' in alarms_data[0]['source'])
        assert_true('VRRP instance is down' in alarms_data[0]['description'])

        self.step.genStep(
            "Verify that Appliance ECVC transitions to VRRP Master state and ECVa raises Alarm to Orchestrator that VRRP 1 is down.")
        self.step.genStep("On ECVC, the Configured and Current Priority is 129 and the state is Master")
        content_ecva_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva_2 = content_ecva_2['mode']
        mode_ecvc_2 = content_ecvc_2['mode']
        assert_true(content_ecva_2['priority'] == 130)
        assert_true(content_ecva_2['priorityState'] == 110)
        assert_true('master' in mode_ecvc_2)
        assert_true('init' in mode_ecva_2)

        self.step.genStep("Un-Shut the lan2 interface of ECVa")
        self.unshut_interface('lan2', self.spsessions[0])
        time.sleep(120)


        self.step.genStep("Verify VRRP state on ECVa transitions to Master and the Alarm is cleared")
        content_ecva_3 = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc_3 = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva_3 = content_ecva_3['mode']
        mode_ecvc_3 = content_ecvc_3['mode']
        assert_true(content_ecva_2['priority'] == 130)
        assert_true(content_ecva_2['priorityState'] == 110)
        assert_true('master' in mode_ecva_3)
        alarms_data_2 = self.spsessions[0].execute("show alarms")
        assert_true('There are no alarms' in alarms_data_2)

    def test_tc_09_vrf_verification_ipsla_monitoring_ping_with_vrrp_down_action(self):
        self.SystemVxoaVrfVRRPIPv6Temp()

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan2 shutdown")

            self.step.genStep("delete vrrp on ecva,ecvc")
            appliancePostBySp("vrrp", data=[], sp=self.sps[0])
            appliancePostBySp("vrrp", data=[], sp=self.sps[1])

            self.step.genStep("On ECVa, delete configure IPSLA.")
            json_data = {}
            ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepks, json_data)
            self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.unshut_interface('lan2', self.spsessions[0])
            list(map(lambda x: x.close(), self.spsessions))




