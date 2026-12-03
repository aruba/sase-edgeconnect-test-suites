import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_12_bgp_advertise_routes_cli_command_validation_vrf
]
class TestBgpAdvertiseRouteCliCommandValidationVRF(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-60470:  Testcase to Verify BGP new CLI commands with vrf.
                 Use default BGP outbound route-map; run CLI command "show bgp segment <segment_id> neighbor <neighbor_ip> advertised-routes"; verify all routes that are permitted in outbound route-map seen in output.  Now disable SD-WAN BGP routes from advertisement in outbound route-map; verify this command's output doesn't show SD-WAN BGP routes.
                 Use custom outbound route-map and deny all types of routes from advertise, and assign this map to a peer.  Run comman "show bgp segment <segment_id> neighbor <neighbor_ip> advertised-routes" & verify none of the routes are seen in the output.
                 sh bgp segment 1 neighbor <redacted-ip> routes
                 sh bgp segment 1 neighbor <redacted-ip> received-routes
                 sh bgp segment 1 neighbor <redacted-ip> advertised-routes
    author: gboga
    """

    def init(self):

        self.advertise_route = (lab_credentials.get('ip_1847') + '/24')
        self.neighbor = self.drive_data['neighbors'][0]  #'<redacted-ip>'
        self.advertise_routes = 'advertised-routes'
        self.vrs_names = [self.drive_data['vrnames'][4]]
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.vrs_names]
        self.vr_g2_ips = [self.tb_params[x + '-G2'] for x in self.vrs_names]
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecva_lan_ips = [self.tb_params[x] for x in self.drive_data['ecva_lan_intf_perfv']]
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecva_vrfs = ['Default', 'Default', 'Default', 'Default', 'Red']
        self.routerId = (lab_credentials.get('ip_1368'))
        self.bgp_asn_red = 300
        self.nbr_asn_red = 300
        self.appliance_b = 'b'
        self.appliance_a = 'a'
        self.deny = "deny"
        self.permit = "permit"
        self.routemap_name = "routemap_red_segment"
        self.vrs = createSpecificVRInfo(self.vrs_names)
        self.bgp_out_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, self.appliance_b)
        self.new_routemap_red_segment = {
            self.routemap_name: {
                "self": self.routemap_name,
                "map_type": "bgp-outbound",
                "prio": {
                    "10": {
                        "self": 10,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-ospf"
                        },
                        "set": {
                            "action": self.deny
                        }
                    },
                    "20": {
                        "self": 20,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-bgp"
                        },
                        "set": {
                            "action": self.deny
                        }
                    },
                    "30": {
                        "self": 30,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "local"
                        },
                        "set": {
                            "action": self.deny
                        }
                    },
                    "40": {
                        "self": 40,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "subshare"
                        },
                        "set": {
                            "action": self.deny
                        }
                    },
                    "50": {
                        "self": 50,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ospf"
                        },
                        "set": {
                            "action": self.deny
                        }
                    },
                    "60": {
                        "self": 60,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": self.deny
                        }
                    }
                }
            }
        }

    def test_12_bgp_advertise_routes_cli_command_validation_vrf(self):

        self.init()

        self.step.genInfo("Update appliance A lan 1 interface with Red segment in deployment page")
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs)

        self.step.genInfo("Configure BGP on VR5")
        self.removeOspfBGPOnVRs([self.vrs[0]], rm_type='bgp')
        self.configBgpOnVR(self.vrs[0], self.ecva_lan_ips[1], vr_asn=300, remote_as=300)

        self.step.genInfo("Configure BGP on appliance A Red segment and VR5")
        self.disableBgp(self.sps[0], self.red_segment)
        self.configBgp(self.sps[0], segment=self.red_segment, asn=self.bgp_asn_red, rtr_id=self.routerId, graceful_restart=True)
        self.addBgpPeer(self.sps[0], segment=self.red_segment, peer_ip=self.vr_g1_ips[0], peer_asn=self.nbr_asn_red)  # VR1
        self.step.genStep('Enable soft reconfiguration on Appliance')
        self.allspsessions[0].execute("bgp segment " + str(self.red_segment_id) + " neighbor " + self.vr_g1_ips[0] + " soft-reconfiguration")
        assert_true(self.isBgpPeersStateEstablished(self.sps[0], segment=self.red_segment, peers=[self.vr_g1_ips[0]]))
        time.sleep(120)
        self.maps_subsh = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.appliance_a)
        route_flag = False
        for prio, val in self.maps_subsh['default_rtmap_to_subsh']['prio'].items():
            if val["match"]["src_proto"] == "bgp":
                if val["set"]["action"] == "permit":
                    route_flag = True
        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.advertise_routes, self.advertise_route, is_routepresent=route_flag)

        self.step.genInfo("disable SD-WAN BGP routes from advertisement in outbound route-map")
        bgp_out_maps = copy.deepcopy(self.bgp_out_maps_orig)
        bgp_out_maps['default_rtmap_bgp_outbound_br']['prio']['65495']['set']['action'] = self.deny
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, bgp_out_maps, self.appliance_b)
        time.sleep(120)

        self.validate_bgp_route_command(self.allspsessions[1], self.red_segment_id, self.neighbor, self.advertise_routes, self.advertise_route)

        self.step.genInfo("Create New route map and disable All the routes from advertisement in outbound route-map")
        bgp_out_maps_new = copy.deepcopy(self.bgp_out_maps_orig)
        bgp_out_maps_new.update(self.new_routemap_red_segment)
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, bgp_out_maps_new, self.appliance_b)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % int(self.red_segment_id), self.sps[1])
        rest_data[self.neighbor]['rtmap_outbound'] = self.routemap_name
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % self.red_segment_id, rest_data, self.sps[1])
        time.sleep(150)
        self.step.genInfo("validate advertised-routes command does not have any routes ")
        cmd = 'sh bgp segment %s neighbor %s %s' % (self.red_segment_id, self.neighbor, self.advertise_routes)
        routes = self.allspsessions[1].execute(cmd)
        assert_true(not routes.split('Advertised routes:')[1])

    def tearDown(self):

        self.step.genStep("teardown")
        self.step.genInfo("Remove BGP on VR5")
        self.removeOspfBGPOnVRs([self.vrs[0]], rm_type='bgp')
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % int(self.red_segment_id), self.sps[1])
        rest_data[self.neighbor]['rtmap_outbound'] = "default_rtmap_bgp_outbound_br"
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % self.red_segment_id, rest_data, self.sps[1])
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, self.bgp_out_maps_orig, self.appliance_b)

        self.step.genInfo("Remove BGP on appliance A Red segment and VR5")
        self.disableBgp(self.sps[0], self.red_segment)
        self.ecva_vrfs = self.drive_data['ecva_vrfs']
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs)
