import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_10_vrf_vrrp_ipsla_interface_vrrpdownaction
]
class test_tc_10_vrf_vrrp_ipsla_interface_vrrpdownaction(SystemVxoaVrfVRRPIPv6Temp,TestCase):
    """
    VRRPv3_13
    Verification of IP SLA monitoring Interface with VRRP down action
    author: Natasha
    """

    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'gms'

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
                    "priority": 128,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }
        self.interval = '50'
        self.attributes_type = 'vrrp-prio'
        self.up_action = 'def-vrrp'
        self.monitor_type = 'port-monitor'
        self.interfcae = 'wan0'
        self.action_port = 'lan2'
        self.dn_action = 'Decrease VRRP Priority'
        self.mgr_port_monitor = 'MGR_port-monitor_2'
        self.opr_port_monitor = 'OPR_port-monitor_3'
        self.dec_prio = 20
        self.sp_names = ['keerthik-ecva', 'keerthik-ecvc']
        self.sps = []
        self.dec_prio = 20
        self.ipsla_data = {"MGR_port-monitor_2": {"mgrName": "MGR_port-monitor_2", "operation": {
            "OPR_port-monitor_3": {"type": "port-monitor", "port-name": self.interfcae}}, "upAction": "def-vrrp",
                                             "downAction": {
                                                 "DN_ACTION_vrrp-prio_4": {"type": "vrrp-prio", "port-name": self.action_port,
                                                                           "dec": self.dec_prio}}, "enable": True,
                                             "enabeStr": "Yes", "comment": "", "interval": 30, "gms_marked": False}}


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
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(appliances)
        # nePk
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.sp_nepk = [a_ne, c_ne]

    def verifyTestScenarios(self):

        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecva,ecvc")
        content_ecva = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecva) becomes the master")
        assert_equal(mode_ecva, "master")
        assert_equal(mode_ecvc, "backup")

        self.step.genStep("Monitor the VRRP page from UP on ECVa and from CLI with show vrrp command")
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)

        self.step.genStep("On ECVa, configure IPSLA with VRRP Monitor")
        self.configpingIPSLA(self.ipsla_data,self.sp_nepk[0])
        time.sleep(60)
        self.checkIPSLAStateUp()



        self.step.genStep("Shutdown the lan2 interface of ECVa")
        self.shut_interface(self.interfcae , self.spsessions[0])
        time.sleep(120)
        self.checkIPSLAStateDown()

        alarms_data = applianceGetBySp("alarm", sp=self.sps[0])['outstanding']
        alarms_data = [x for x in alarms_data if x['source'] == 'lan2:vrid10']
        assert_true('lan2:vrid10' in alarms_data[0]['source'])
        assert_true('VRRP state changed from Master to Backup' in alarms_data[0]['description'])

        self.step.genStep(
            "Verify that Appliance ECVC transitions to VRRP Master state and ECVa raises Alarm to Orchestrator that VRRP 1 is down.")
        self.step.genStep("On ECVC, the Configured and Current Priority is 129 and the state is Master")
        content_ecva_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva_2 = content_ecva_2['mode']
        mode_ecvc_2 = content_ecvc_2['mode']
        assert_true(content_ecva_2['priority'] == 130)
        self.step.genStep('The default prio is 130, then now the current prip is %s, the prio is descreased to %s.' % (self.dec_prio, 110))
        assert_true(content_ecva_2['priorityState'] == 110)
        assert_true('master' in mode_ecvc_2)
        assert_true('backup' in mode_ecva_2)

        self.step.genStep("Un-Shut the lan2 interface of ECVa")
        self.unshut_interface(self.interfcae, self.spsessions[0])
        time.sleep(120)
        self.checkIPSLAStateUp()

        self.step.genStep("Verify VRRP state on ECVa transitions to Master and the Alarm is cleared")
        content_ecva_3 = applianceGetBySp(RestURL.VRRP, sp=self.sps[0])[0]
        content_ecvc_3 = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        mode_ecva_3 = content_ecva_3['mode']
        mode_ecvc_3 = content_ecvc_3['mode']
        assert_true('master' in mode_ecva_3)
        assert_true('backup' in mode_ecvc_3)
        alarms_data_2 = self.spsessions[0].execute("show alarms")
        print(alarms_data_2)
        if "Alarm Id:" in alarms_data_2:
            assert_true("ntpd_server_unreachable" in alarms_data_2)
        else:
            assert_true('There are no alarms' in alarms_data_2)

    def test_tc_10_vrf_vrrp_ipsla_interface_vrrpdownaction(self):
        self.SystemVxoaVrfVRRPIPv6Temp()

    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecva,ecvc")
            self.deleteVRRPByRest()

            self.step.genStep("On ECVa, delete configure IPSLA.")
            json_data = {}
            for nepk in self.sp_nepk:
                ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, json_data)
                self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.unshut_interface(self.interfcae , self.spsessions[0])
            list(map(lambda x: x.close(), self.spsessions))
