import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_aa_zbf_teardown
]
class TestZBFTeardown(TestCase):
    """
    Teardown for Zone Based Firewall cases: delete zones, overlays, security policies.
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.indexes = ['a', 'b', 'c']

    def test_ZBFTeardown(self):
        self.step.genStep("Delete Overlays.")
        self.__delOverlays()

        self.step.genStep("Delete security policies for each appliance.")
        self.__delSecurityPolicies()

        self.step.genStep("Delete acls for each appliance.")
        self.__delACLs()

        self.step.genStep("Delete zones.")
        self.__delZones()

        self.step.genStep("Delete Opt policies.")
        self.__delOptimizationPolicies()

        self.step.genStep("Enable Ipsla.")
        self.__enableIpsla()

        self.step.genStep("Delete service name.")
        self.__delServiceName()

    def __delServiceName(self):
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {})

    def __enableIpsla(self):
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enableIpslaRuleOrchestration'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})
        self.nextId_data = {
            "nextId": 1
        }
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)

    def __delOverlays(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def __delOptimizationPolicies(self):
        opt = {"data":
                   {"map1":
                        {"prio":
                             {"65535":
                                  {"comment":"",
                                   "set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},
                                   "match":{"0":{"acl":""}}}}}},
               "options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}
        list(map(lambda x: appliancePostByIndex(RestURL.OPTIMIZATION_MAPS, opt, x), self.indexes))

    def __delACLs(self):
        acls = {"data":{},"options":{"merge":False,"delDependent":True}}
        list(map(lambda x: appliancePostByIndex(RestURL.ACLS, acls, x), self.indexes))

    def __delSecurityPolicies(self):
        smap = {"data":{"map1":{}},"options":{"merge":False,"templateApply":False}}
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, smap, x), self.indexes))

    def tearDown(self):
        pass
