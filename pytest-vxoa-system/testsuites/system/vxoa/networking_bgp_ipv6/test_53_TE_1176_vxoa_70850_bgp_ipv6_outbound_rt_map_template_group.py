import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_53_TE_1176_vxoa_70850_bgp_ipv6_outbound_rt_map_template_group
]
class test_53_TE_1176_vxoa_70850_bgp_ipv6_outbound_rt_map_template_group(SystemVxoaBgpIPv6, TestCase):
    """
    TE-1176: Appliance rebooted After adding new Prefix list to existing BGP route map rule <redacted-ip>_91861

    author: sselvarajan
    Category/group:Routing
    Feature:BGP- Outbound routemap, route redistribution, template group-BGP Outbound
    CFD: VXOA-70850/TE-1176
    Supported version: 9.3.x

    Test Steps:
        1)Establish BGP session btw Cisco VR4  & VR5 and ECVB
        2)From Orchestrator , navigate to  Template >> Route Redistribution Maps >> Redistribute Routes To BGP Outbound
            >> Add route map  Say “ test_1176” >> Add rule matching source protocol as SDWAN_Local/Static and
            set commiunity..
        3)Select this route map “test_1176” under the BGP Outbound route map.
        4)Verify the SDWAN fabric routes are present in VR5 and metric/community.
        4)Now configure the new rule to say “1050” as priority in“Route Redistribution Maps” with 25 prefix list and
         source protocal as BGP.
        5)Verify only 20 matching prefixes are present in VR5.
        6)Verify appliance ecvb does not reboot.

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, ecvb lan1 VR4 g1 default segment

    """

    def init(self):
        self.gmsrest = GmsRest()
        self.vr_names = [self.drive_data['vrs'][4], self.drive_data['vrs'][3]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 200
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_asn = 100
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0],
                                 self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 200
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.vr_comm = "191:91"
        self.bgp_comm = "200:200,301:201,401:202"
        self.bgp_med = "50"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc43"
        self.peer_ip2 = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.peer_local_interface2 = 'lan1.10'
        self.peer_asn2 = 300
        self.bgp_vr2 = self.vrs[1]
        self.vr2_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]
        self.vr_bgp_conf = ["route-map map1 permit 10", "set community {}".format(self.vr_comm), "exit",
                            "router bgp {}".format(str(self.peer_asn2)), "address-family ipv6",
                            "neighbor {} route-map map1 out".format(self.vr2_bgp_neighbor),
                            "neighbor {} send-community".format(self.vr2_bgp_neighbor), "exit", "exit", "exit"]
        self.del_vr_bgp_conf = ["no route-map map1 permit 10", "exit"]
        self.add_vr4_ipv6_static_rt = "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      (lab_credentials.get('ip6_0773') + "/128")
        self.exp_prefixes = self.vr4_ipv6_static_rts + self.add_vr4_ipv6_static_rt.split(',')
        self.template_rtmap_name = "test_1176"

    def addAdditionalBgpPeersOnSp(self):
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip2,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface2,
                            peer_asn=self.peer_asn2, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=False, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

    def addAdditionalBgpConfOnVr(self):
        self.configIPv6BgpOnVR(self.bgp_vr2, self.vr2_bgp_neighbor, multi_hop=self.multi_hop,
                               max_hop_cnt=self.max_hop_cnt,
                               vr_asn=self.peer_asn2, remote_as=self.sp_asn,
                               redistribute=self.vr_redistribute, password=self.vr_md5_pwd)

    def test_53_TE_1176_vxoa_70850_bgp_ipv6_outbound_rt_map_template_group(self):
        self.confIPv6StaticRtsInVr(self.bgp_vr2, [{'route': x, 'nh': 'Null0'} for x in self.add_vr4_ipv6_static_rt.split(',')])
        self.systemVxoaBgpIPv6()
        time.sleep(5)
        self.step.genStep("Verify routes present in sh rtm rib output")
        self.verify_rtm_rib(self.ecvb_session, self.exp_prefixes, nexthop=self.peer_ip2)
        self.verify_route_adverised_to_neighbor(self.ecvb_session, self.exp_sp_bgp_peers[0], self.exp_prefixes)
        self.step.genStep("Verify matching local BGP routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False)
        self.step.genStep("Configure BGP outbound route-map from GMS template group")
        self.template_bgp_rtmap = "rtmap_bgp_ipv6_template_te1176"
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
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.template_rtmap_name, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

        time.sleep(10)
        self.step.genStep("Verify matching SDWAN fabric routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_vr_bgp_rts, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False)
        self.step.genStep("Verify community value for the routes {}".format(self.exp_vr_bgp_rts))
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_vr_bgp_rts, self.bgp_comm.replace(',', ' '))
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
                                            "bgp_community": self.bgp_comm,
                                            "bgp_comm_action": "append"
                                        },
                                        "match": {
                                            "src_proto": "bgp",
                                            "prefix": "|".join(self.add_vr4_ipv6_static_rt.split(','))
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
        self.step.genStep("Verify BGP only route prefixes {} from ecvb present in VR5 and prefixes {} are not "
                          "present in VR5".format(self.add_vr4_ipv6_static_rt.split(',')[:20],
                                                  self.add_vr4_ipv6_static_rt.split(',')[-5:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.add_vr4_ipv6_static_rt.split(',')[:20], full_details=False)
        self.verifyVrBgpRoutes(self.bgp_vr, self.add_vr4_ipv6_static_rt.split(',')[-5], full_details=False,
                               negative=True)
        self.step.genStep("Verify appliance ecvb not went down after applying route-map redistribution"
                          " template with 25 prefixes ")
        assert_false(session.waitForAppliancesToReboot([self.ecva_session], unreachableTimeout=60))

    def tearDown(self):
        try:
            self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr2)
            self.confIPv6StaticRtsInVr(self.bgp_vr2,
                                       [{'route': x, 'nh': 'Null0'} for x in self.add_vr4_ipv6_static_rt.split(',')],
                                       remove=True)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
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
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
