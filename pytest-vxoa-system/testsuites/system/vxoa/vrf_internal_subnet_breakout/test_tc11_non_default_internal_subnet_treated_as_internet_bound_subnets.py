import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc11_non_default_internal_subnet_treated_as_internet_bound_subnets
]
class test_tc11_non_default_internal_subnet_treated_as_internet_bound_subnets(SystemVrfInternalSubnetBreakoutTemp,SystemVxoaTemp, TestCase):
    """

    TE-991: Internal Subnet treated as Internet Bound subnets with VRF -Segmentation (VXOA-62783)
    author: vasundhara
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface2]
        self.vrfs = ["red"]
        self.zones = ["Default"]

        self.test_overlay = "new_overlay"
        self.hub_nepk = "2.NE"
        self.src_segment = "red"
        self.beyond9600 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0444')))


    def test_tc11_non_default_internal_subnet_treated_as_internet_bound_subnets(self):
        vrf_seg_id = self.get_segment_id(segment=self.src_segment)
        #default_seg_id = self.get_segment_id(segment=self.dst_segment)
        vrf_seg = self.src_segment + " (" + str(vrf_seg_id) + ")"
        vrf_zone_map = applianceGetBySp(tail_url="vrfZonesMap", sp=self.sp1)
        vrfs_zones = vrf_zone_map[str(vrf_seg_id)]
        for zones in list(vrfs_zones.values()):
            if zones['name'] == "Unknown":
                unknown_zone_id = zones['id']
                break
                
                
        default_zone_id = self.get_zone_id_vrf('Default', 'Default')
        default_zone = 'Default' + " (" + str(default_zone_id) + ")"
        unknown_zone = 'Unknown' + " (" + str(unknown_zone_id) + ")"

        BIOdetail = {'name': self.test_overlay,
                     'topology': {'topologyType': 2, 'hubs': []},
                     'wanPorts': {"primary": ['2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout","backhaul_via_overlay" ],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_"+self.test_overlay+"\":{\"entry\":{\"1000\":{\"application\":\"Icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        expected_flow_detail_internet = [
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'SDWAN Fabric',
             'value': '(0x14b):Internal Default-Route I-Src I-Dst'},

            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action',
             'value': 'to_autovrf-ecvc_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': 'to_autovrf-ecvc_' + self.test_overlay},
        ]
        if self.beyond9600:
            expected_flow_detail_internet[0]["value"]='(0x4b,0x1,0x0,0x0):Internal Default-Route I-Src I-Dst'

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.test_overlay, sps=[self.sp1, self.sp2])

        self.step.genStep("Creating one appliance as hub")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_nepk,{"id": self.hub_nepk, "networkRole": 1})
        time.sleep(60)
        self.step.genStep("autovrf-ecva created as hub")
        self.enableSubnetSharing_vrf(self.sps)

        self.add_route_vrf(sps=[self.sp2], prefix=self.route_prefix,vrf="Default")
        #self.add_route_vrf(sps=[self.sp1], prefix=self.route_prefix, vrf="Default")
        time.sleep(30)
        self.add_segments()
        time.sleep(100)
        self.add_internal_subnet(vrfs=['Default'], subnets=[(lab_credentials.get('ip_3077') + "/16")])
        self.add_internal_subnet(vrfs=['Default'], subnets=[("0.0.0.0/0")])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,zones=self.zones)
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=(lab_credentials.get('ip_0047')))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=(lab_credentials.get('ip_0047')), sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_detail_internet))





