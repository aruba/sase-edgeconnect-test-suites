import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_equal
from templates.vxoa.system_vxoa_vrf_loopback import *

pytestmark = [
    pytest.mark.vrf_loopback,
    pytest.mark.test_09_test_loopback_TE_1201
]

class test_09_test_loopback_TE_1201(SystemVxoaTemp, TestCase):
    """
    VXOA-73040
    author: Vasundhara
    Category/group: Loopback

    CFD: Bug-id:VXOA-71375 -- Ping IPSLA not working
    Task-id:TE-1201
    Supported version: 9.4.2+

    Steps:
    1. Create BIO
    2. Create Loopback interface "lo2" on ECVB
    3. Create PING IPSLA using loopback lo2
    4. Delete loopback and validate "lo2" should not come in ipsla list of ECVB
    """

    def init(self):
        self.step.genStep("Creating overlays")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']

        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']

        self.sp2lo2 = (lab_credentials.get('ip_2370'))
        self.metric_default = 50
        self.lan0_ipsla_name = "MGR_ip-monitor_2"
        self.metric_add0 = 25
        self.metric_add1 = 20

    def test_09_test_loopback_TE_1201(self):

        self.step.genStep("Creating overlays")
        BIOdetail = {'name': "loopback",
                         'wanPorts': {"primary": ['1', '2'], "backup": []},
                         'boostTraffic': True,
                         'zoneId': 0,
                         'overlayFallbackOption': '1',
                         'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                            "localBreakout": {"primary": ["2"], "backup": []}},
                         'match': {
                             "overlayAcl": "{\"data\":{\"Overlay_loopback\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")
        self.applyBIO(BIO="loopback",sps=self.sps)
        # add loopback

        self.step.genInfo("Create loopback interface lo2 in SP2")
        self.spsessions[1].execute(("interface lo2 virtual loopback ipaddress %s netmask 255.255.255.255") % self.sp2lo2)

        self.step.genStep("Configure IPSLA on appliance B")
        self.configHTTPIPSLA()
        time.sleep(40)
        ## validation
        output = self.spsessions[1].execute("show ip-tracking ipsla-if-debug")
        assert_true("lo2" in output)
        assert_true(self.sp2lo2 in output)
        self.deleteLoopback(self.sps[1], interfaces=["lo2"])
        output = self.spsessions[1].execute("show ip-tracking ipsla-if-debug")
        assert_false("lo2" in output)
        assert_false(self.sp2lo2 in output)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.removeBIO()
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, {}, self.sps[1])

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configHTTPIPSLA(self):
        json_data = {
                self.lan0_ipsla_name: {
                    "mgrName": self.lan0_ipsla_name,
                    "operation": {
                        "OPR_ip-monitor_3": {
                            "type": "ip-monitor",
                            "ip-monitor-ip": (lab_credentials.get('ip_1722')),
                            "ka": 1,
                            "up-thresh": 3,
                            "dn-thresh": 30,
                            "port-name": "lo2",
                            "loss-dn-thresh": "0",
                            "loss-up-thresh": "0",
                            "metric-combination": "metric-or",
                            "rtt-dn-thresh": "0",
                            "rtt-up-thresh": "0",
                            "sample-int": 300
                        }
                    },
                    "upAction": "def-alarm",
                    "downAction": "alarm",
                    "enable": True,
                    "comment": "",
                    "interval": "30",
                    "gms_marked": False
        }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[1])
        self.step.genStep("Create IPSLA Response: %s" % ret)






















































