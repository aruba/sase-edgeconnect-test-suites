import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_cfd,
    pytest.mark.test_TE_946_VXOA_61082_OrchTemplate
]
class TestTE946VXOA61082OrchTemplate(SystemVxoaOspfVrf, TestCase):
    """
        VXOA-62910:  to verify OSPF outbound rtmap rules configured from template.
        author: rbaranwal
        Category/group: Routing
        Feature: OSPF
        CFD: TE-946 VXOA-61082: OSPF route map rule with "Deny" option is not working GMS-9.1.2.40029 VXOA-<redacted-ip>_91683
        Supported version: <redacted-ip>+
        test steps:
            1. Verify non default route map configured from template and rules work accordingly
            and rtm redist table is consistent
        """
    def init(self):
        self.default_rtmap_ospf = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65520": {"set": {"action": "deny"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}
        self.template_rtmap = {"rtmap_ospf_template": {
            "map_type": "ospf-out", "prio": {
                    "1000": {"set": {"action": "permit"},
                             "match": {"ospf_tag": "", "prefix": "", "comm_flt": "", "src_proto": "subshare"},
                             "comment": "", "gms_marked": False, "enabled": True}}}
        }
        self.rtr_id = (lab_credentials.get('ip_0381'))
        self.vr_names = [self.tb_vrs[1]]  # using VR2
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.ospf_on_vr = {
            '0': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[1],  # VR2
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecva_wan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                ]
            }
        }
        self.ospf_learned_route = '.'.join(self.ecvb_lan_ips[0].split('.')[0:-1]) + '.0/' + '24'

    def test_TE_946_VXOA_61082_OrchTemplate(self):
        self.step.genStep("Scenario 8: Verify non default route map configured from template and "
                          "rules work accordingly and rtm redist table is consistent")
        self.template_ospf_rtmap = "rtmap_ospf_template"
        template_data = ["mgmtServices", "ospf", "routesRedistributeMaps"]
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", template_data)

        template_data = {
                "name": "Default Template Group",
                "templates": [{
                        "name": "ospf",
                        "valObject": {
                            "vrf": {
                                "0": {
                                    "enable": "true",
                                    "adminStatus": "none",
                                    "helloInterval": 10,
                                    "deadInterval": 40,
                                    "transmitDelay": 1,
                                    "retransmitInterval": 4,
                                    "redistMapToOSPF": "",
                                    "authKey": "",
                                    "authType": "Don't apply",
                                    "md5Key": "",
                                    "md5Password": ""
                                }
                            }
                        }
                    },
                    {
                        "name": "routesRedistributeMaps",
                        "valObject": {
                            "options": {
                                "merge": "true",
                                "currentMapType": "ospf-out",
                                "currentMapName": self.template_ospf_rtmap
                            },
                            "data": {
                                "maps": {
                                    "rtmap_ospf_template": {
                                        "map_type": "ospf-out",
                                        "prio": {
                                            "1000": {
                                                "set": {
                                                    "action": "permit"
                                                },
                                                "match": {
                                                    "prefix": "",
                                                    "comm_flt": "",
                                                    "ospf_tag": "",
                                                    "src_proto": "subshare"
                                                },
                                                "gms_marked": False,
                                                "enabled": True
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                ]
            }
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group", template_data)
        template_data = {"templateIds": ["Default Template Group"]}
        for sp in self.sps:
            nepk = self.gmsrest.getAppliancesNepk(sp['name'])
            postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(nepk), template_data)
        time.sleep(180)
        self.disableOspf(self.app_a, del_areas_intf=False)
        self.configOspf(self.app_a, rtr_id=self.rtr_id, redist_map=self.template_ospf_rtmap)
        time.sleep(60)
        self.match_rtm_redist_output(self.app_a_session, self.template_rtmap)
        assert_true(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))

    def ConfigOSPF_rtmap(self, appliance, data):
        o = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, data, appliance)
        logging.info("{}".format(o))
        return True

    def tearDown(self):
        self.ConfigOSPF_rtmap(self.app_a, self.default_rtmap_ospf)
        self.configOspf(self.app_a, rtr_id=self.rtr_id, redist_map='default_rtmap_to_ospf')
