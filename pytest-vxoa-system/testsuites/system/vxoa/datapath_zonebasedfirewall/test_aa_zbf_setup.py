import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.globals import *
from api.common.utils import compareVersion

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_aa_zbf_setup
]
class TestZBFSetup(TestCase):
    """
    Setup for Zone Based Firewall cases: enable overlay manager, auto subnet, add zones, overlays, security policies.
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.zones = self.drive_data['zones']
        self.business = self.drive_data['overlays'][0]
        self.catchall = self.drive_data['overlays'][1]
        self.business2 = self.drive_data['overlays'][2]
        self.acl_business = self.drive_data['acls'][0]
        self.acl_store_to_corporate = self.drive_data['acls'][1]
        self.service_name = self.drive_data['service_name'][0]
        self.indexes = ['a', 'b', 'c']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.indexes]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond_8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.beyond_9020 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0388')))
        self.gms_version = GmsTestGlobals.getGMSVersion()
        self.gms_beyond_903 = compareVersion(self.gms_version, '9.0.3')

    def test_ZBFSetup(self):
        self.step.genStep("Enable Overlay Manager.")
        self.__enableOverlayManager()

        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()

        if self.gms_beyond_903:
            self.zones.remove('Default')
        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)

        self.step.genStep("Add service name: %s." % self.service_name)
        self.__addServiceName()

        self.step.genStep("Add Overlays: %s, %s, %s." % (self.business, self.business2, self.catchall))
        self.__addOverlays()

        self.step.genStep("Add acls for each appliance: %s, %s." % (self.acl_business, self.acl_store_to_corporate))
        self.__addACLs()
        time.sleep(100)

        self.step.genStep("Add security policies for each appliance with the acls configured.")
        self.__addSecurityPolicies()

        self.step.genStep("Add opt policies for tcp opt and non opt traffic.")
        self.__addOptimizationPolicies()

        self.step.genStep("Disable ipsla.")
        self.__disableIpsla()

        if self.beyond_8192:
            self.step.genStep("Disable enforce overlay.")
            self.__disableEnforceOverlay()

    def __addServiceName(self):
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {"service_1": {"name": self.service_name}})

    def __disableIpsla(self):
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enableIpslaRuleOrchestration'] = False
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)

    def __enableOverlayManager(self):
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __addOverlays(self):
        tga1Subnet = '.'.join(self.tb_params["TG1_DPIP"].split('.')[0:3]) + ".0/24"
        tgc1Subnet = '.'.join(self.tb_params["TG5_DPIP"].split('.')[0:3]) + ".0/24"

        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        business_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.business})])
        catchall_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.catchall})])
        ol_business = {'name': self.business,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': business_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay","service_1","local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_business2 = {'name': self.business2,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': business_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay","service_1","local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Business2\":{\"entry\":{\"1000\":{\"vlan\":\"5\",\"permit\":true,\"comment\":\"\"},\"1010\":{\"src_ip\":\"%s\",\"dst_ip\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"%(tgc1Subnet,tga1Subnet)}}
        ol_catchall = {'name': self.catchall,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': catchall_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay","service_1","local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(ol_business)
        self.gmsrest.addOverlay(ol_business2)
        self.gmsrest.addOverlay(ol_catchall)

    def __addACLs(self):
        acls = {"data":
                         {self.acl_business:
                              {"entry":
                                   {"10": {"application": "Bfd", "comment": "UDP Port: 3785", "permit": True},
                                    "20": {"application": "Microsoft", "comment": "TCP Port: 4125", "permit": True},
                                    "30": {"application": "Netiq", "comment": "TCP Port: 10116", "permit": True},
                                    "40": {"protocol": "icmp", "comment": "", "permit": True}}},
                          self.acl_store_to_corporate:
                              {"entry":
                                   {"10": {"either_port": "80", "comment": "", "permit": True},
                                    "20": {"either_port": "21", "comment": "", "permit": True},
                                    "30": {"either_port": "443", "comment": "", "permit": True},
                                    "40": {"protocol": "icmp", "comment": "", "permit": True}}}},
                     "options": {"merge": False, "delDependent": True}}

        list(map(lambda x: appliancePostByIndex(RestURL.ACLS, acls, x), self.indexes))

    def __addSecurityPolicies(self):
        if self.gms_beyond_903:
            smap = {"data":
                        {"map1":
                             {"1_3":
                                  {"prio":
                                       {"10": {"match": {"acl": self.acl_store_to_corporate},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "2_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_2":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_3":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_3":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_5":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_3":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_1":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                              "7_7":
                                  {"prio":
                                      {"10": {"match": {"acl": "acl_business"}, "misc": {"rule": "enable", "logging": "disable"},
                                          "comment": "", "gms_marked": False, "set": {"action": "deny"}},
                                       "65535": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                             "gms_marked": False, "set": {"action": "allow"}}}}}},
                    "options": {"merge": False, "templateApply": False}}
        else:
            smap = {"data":
                        {"map1":
                             {"1_3":
                                  {"prio":
                                       {"10": {"match": {"acl": self.acl_store_to_corporate},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "1_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "2_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_6":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_2":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_3":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "6_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_3":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "5_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_5":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_3":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "4_1":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_1":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_4":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                               "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "3_5":
                                  {"prio":
                                       {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "deny"}}}},
                              "8_8":
                                  {"prio":
                                       {"10": {"match": {"acl": "acl_business"},
                                               "misc": {"rule": "enable", "logging": "disable"},
                                               "comment": "", "gms_marked": False, "set": {"action": "deny"}},
                                        "65535": {"match": {"acl": ""},
                                                  "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                  "gms_marked": False, "set": {"action": "allow"}}}}}},
                    "options": {"merge": False, "templateApply": False}}
        time.sleep(30)
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, smap, x), ['a']))
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, smap, x), ['b']))
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, smap, x), ['c']))


    def __addOptimizationPolicies(self):
        opt = {"data":
                   {"map1":
                        {"prio":
                             {"10":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_business'][0]}}},
                              "20":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_store_to_corporate'][0]}}},
                              "30":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_for_negative'][0]}}},
                              "40":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_for_allow_all'][0]}}},
                              "50":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"none","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_business'][1]}}},
                              "60":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"none","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_store_to_corporate'][1]}}},
                              "70":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"none","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_for_negative'][1]}}},
                              "80":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"none","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"either_port":self.drive_data['ports_for_allow_all'][1]}}},
                              "65535":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":""}}}}}},
               "options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}

        list(map(lambda x: appliancePostByIndex(RestURL.OPTIMIZATION_MAPS, opt, x), self.indexes))

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def __disableEnforceOverlay(self):
        list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
