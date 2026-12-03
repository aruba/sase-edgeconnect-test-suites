import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gms_dependency import *
from session import waitForAppliancesToReboot
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_61_TE_1176_vxoa_70850_bgp_outbound_map_from_gms_template_group
]
class test_61_TE_1176_vxoa_70850_bgp_outbound_map_from_gms_template_group(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    TE-1176: Appliance rebooted After adding new Prefix list to existing BGP route map rule <redacted-ip>_91861
    Testbed: SQA_Auto_VRF6

    author: sselvarajan
    Category/group:Routing
    Feature:BGP- Outbound routemap, route redistribution, template group-BGP Outbound
    CFD: VXOA-70850/TE-1176
    Supported version: 9.2.x
    ECVA configurations done in setup testcase:  BGP configured between wan2 & vr2 on the Default Segment
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on default segment.
                                                 Disabled 'Tag BGP communities to routes' on default segment.
    Test Steps:
        1)Establish BGP session btw Cisco VR2 and ECVA
        2)From Orchestrator , navigate to  Template >> Route Redistribution Maps >> Redistribute Routes To BGP Outbound
            >> Add route map  Say “ test_1176” >> Add rule matching source protocol as SDWAN_Local/Static and
            set commiunity as 21:11.
        3)Select this route map “test_1176” under the BGP Outbound route map.
        4)Verify the SDWAN fabric routes are present in VR2 and metric/community.
        4)Now configure the new rule to say “1050” as priority in“Route Redistribution Maps” with 25 prefix list.
        5)Verify only 20 matching prefixes are present in VR2.
        6)Verify appliance ecva does not reboot.

    """

    def init(self):
        self.gmsrest = GmsRest()
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][0]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][1]
        self.match_prefix = self.ecva_def_seg_static_prefixes[0]
        self.exp_prefixes = self.ecva_def_seg_static_prefixes[:]
        self.vr2 = createSpecificVRInfo([self.tb_vrs[1]])[0]
        self.vr2_bgp_asn = 200
        self.ecvb_def_seg_bgp_local_comm = ' '.join(self.drive_data["ecvb_def_seg_bgp_local_comm"])
        self.metric = '50'
        self.bgp_comm = '21:11'
        self.nw_bgp_comm = '31:11'
        self.template_rtmap_name = "test_1176"
        self.template_rtmap = {"rtmap_bgp_template": {
            "map_type": "bgp-outbound", "prio": {
                "1000": {"set": {"action": "permit"},
                         "match": {"bgp_tag": "", "prefix": "", "comm_flt": "21:111", "src_proto": "subshare"},
                         "comment": "", "gms_marked": False, "enabled": True}}}
        }
        st_subnet = (lab_credentials.get('ip_2659') + "/24")
        self.ecva_nw_static_route = \
            [st_subnet.replace(st_subnet.split('.')[2], str(int(st_subnet.split('.')[2]) + i)) for i in range(25)]

    def test_61_TE_1176_vxoa_70850_bgp_outbound_map_from_gms_template_group(self):
        self.step.genStep("Configure BGP outbound route-map from GMS template group")
        self.template_bgp_rtmap = "rtmap_bgp_template_te1176"
        template_data = ["routesRedistributeMaps"]
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", template_data)
        template_data = {
            "name": "Default Template Group",
            "templates": [{
                    "name": "routesRedistributeMaps",
                    "valObject": {
                        "options": {
                            "merge": "true",
                            "currentMapType": "bgp-outbound",
                            "currentMapName": self.template_bgp_rtmap
                        },
                        "data": {
                            "maps": {
                                self.template_rtmap_name: {
                                    "map_type": "bgp-outbound",
                                    "prio": {
                                        "1045": {
                                            "set": {
                                                "action": "permit",
                                                "bgp_community": self.bgp_comm,
                                                "bgp_comm_action": "append"
                                            },
                                            "match": {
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
        
        self.step.genStep("Select the route_map {} under BGP outbound route-map".format(self.template_bgp_rtmap))
        self.addBgpPeer(self.ecva, segment=self.default_segment, peer_ip=self.vr_g1_ips[1], peer_asn=self.vr2_bgp_asn,
                        rtmap_inbound=self.default_seg_bgp_in_rtmap,
                        rtmap_outbound=self.template_rtmap_name)  # VR2
        time.sleep(20)
        self.step.genStep("Verify routes in VR2")
        vr2_bgp_rts_data = self.getVrBgpRoutes(self.vr2['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr2['name'], str(vr2_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr2_bgp_rts_data]
        self.step.genStep(
            "Verify the prefixes %s present in BGP routes on the %s." % (self.ecvb_def_seg_static_prefixes, self.vr2['name']))
        assert_true(all([True if x in subnets else False for x in self.ecvb_def_seg_static_prefixes]))

        self.step.genStep(
            "Verify the prefixes %s have the metric %s, bgp comm %s appended to the existing comm %s on the %s." % (
                self.ecvb_def_seg_static_prefixes, self.metric, self.bgp_comm, self.ecvb_def_seg_bgp_local_comm, self.vr2['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr2_bgp_rts_data if x['prefix'] in self.ecvb_def_seg_static_prefixes and x[
            'metric'] == self.metric and self.bgp_comm in x['community'] and self.ecvb_def_seg_bgp_local_comm in x[
                                                  'community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.ecvb_def_seg_static_prefixes))
        self.addStaticRoutesOnSp(self.ecva, self.default_segment, prefixes=self.ecva_nw_static_route)
        self.step.genStep("Configure new rule in template group route-map {} with 25 "
                          "matching prefixes.".format(self.template_bgp_rtmap))
        template_data = {
            "name": "Default Template Group",
            "templates": [{
                "name": "routesRedistributeMaps",
                "valObject": {
                    "options": {
                        "merge": "true",
                        "currentMapType": "bgp-outbound",
                        "currentMapName": self.template_bgp_rtmap
                    },
                    "data": {
                        "maps": {
                            self.template_rtmap_name: {
                                "map_type": "bgp-outbound",
                                "prio": {
                                    "1045": {
                                        "set": {
                                            "action": "permit",
                                            "bgp_community": self.bgp_comm,
                                            "bgp_comm_action": "append"
                                        },
                                        "match": {
                                            "src_proto": "subshare"
                                        },
                                        "gms_marked": False,
                                        "enabled": True
                                    },
                                    "1050": {
                                        "set": {
                                            "action": "permit",
                                            "bgp_community": self.nw_bgp_comm,
                                            "bgp_comm_action": "append"
                                        },
                                        "match": {
                                            "src_proto": "local",
                                            "prefix": "|".join(self.ecva_nw_static_route)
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
        time.sleep(60)
        self.step.genStep("Verify local/static routes from ecva present in VR2")
        nw_vr2_bgp_rts_data = self.getVrBgpRoutes(self.vr2['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr2['name'], str(nw_vr2_bgp_rts_data)))
        nw_subnets = [x['prefix'] for x in nw_vr2_bgp_rts_data]
        self.step.genStep(
            "Verify the prefixes %s present in BGP routes on the %s." % (self.ecva_nw_static_route[:-5], self.vr2['name']))
        assert_true(all([True if x[:-3] in nw_subnets else False for x in self.ecva_nw_static_route[:-5]]))
        assert_true(all([True if x[:-3] not in nw_subnets else False for x in self.ecva_nw_static_route[-5:]]))
        self.step.genStep("Verify appliance ecva not went down after applying route-map redistribution"
                          " template with 25 prefixes ")
        assert_false(session.waitForAppliancesToReboot([self.ecva_session], unreachableTimeout=30))

    def tearDown(self):
        try:
            self.addBgpPeer(self.ecva, segment=self.default_segment, peer_ip=self.vr_g1_ips[1],
                            peer_asn=self.vr2_bgp_asn,
                            rtmap_inbound=self.default_seg_bgp_in_rtmap,
                            rtmap_outbound=self.default_seg_bgp_out_rtmap)
            self.step.genStep("Delete route-map in template")
            del_rtmap_data = {
                                "name": "Default Template Group",
                                "comment": "",
                                "templates": [
                                    {
                                        "name": "routesRedistributeMaps",
                                        "valObject": {
                                            "options": {
                                                "merge": "true",
                                                "currentMapType": "bgp-outbound"
                                            },
                                            "data": {
                                                "maps": {}
                                            }
                                        }
                                    }
                                ]
                            }
            postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group",
                               del_rtmap_data)
            postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", [])
            self.step.genStep("clear all template")
            rm_template_data = {"templateIds": []}
            for sp in self.sps:
                nepk = self.gmsrest.getAppliancesNepk(sp['name'])
                postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(nepk), rm_template_data)
            self.removeStaticRoutesOnSp(self.ecva, self.default_segment, self.ecva_nw_static_route)
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr2])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
