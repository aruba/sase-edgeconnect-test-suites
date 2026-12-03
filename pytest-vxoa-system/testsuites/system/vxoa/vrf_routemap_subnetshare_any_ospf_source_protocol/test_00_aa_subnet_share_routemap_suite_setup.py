import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_00_aa_subnet_share_routemap_suite_setup
]
class TestSubnetShareRouteMapSuiteSetup(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58540: Testcase to setup environment for Route map enhancement feature Feature Test.
	            Add Red segment, create ospf and bgp on appliances and vrs.
    author: gboga
    """
    def init(self):
        self.vrfs_sp1 = [self.all_segments[0], self.all_segments[0]]
        self.vrfs_sp2 = [self.all_segments[0], self.all_segments[1], self.all_segments[1]]
        self.zones = self.drive_data["all_zones"]
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.app_a_interfaces = self.drive_data["app_a_lan_intrfcs"]
        self.app_b_interfaces = self.drive_data["app_b_lan_intrfcs"]
        self.app_a_wan_labels = self.drive_data['all_wan_labels']
        self.app_b_wan_labels = self.drive_data['all_wan_labels']
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.ecva_vrfs = self.drive_data['ecva_vrfs']
        self.ecvb_vrfs = self.drive_data['ecvb_vrfs']
        self.routerId = (lab_credentials.get('ip_1368'))
        self.ospf_area = 0
        self.ospf_proc_id = 1
        self.ospf_wildcard_mask = ('0.0.0.255')
        self.BIO = self.drive_data["BIO"][0]
        self.ecva_lan_ips = [self.tb_params[x] for x in self.drive_data['ecva_lan_intf_perfv']]
        self.ecva_wan_ips = [self.tb_params[x] for x in self.drive_data['ecva_wan_intf_perfv']]
        self.ecvb_lan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_lan_intf_perfv']]
        self.ecvb_wan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_wan_intf_perfv']]
        self.ecva_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_lan_ips]
        self.ecva_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_wan_ips]
        self.ecvb_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_lan_ips]
        self.ecvb_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_wan_ips]
        self.vrs_names = self.drive_data['vrnames']
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.vrs_names]
        self.vr_g2_ips = [self.tb_params[x + '-G2'] for x in self.vrs_names]
        self.vrs = createSpecificVRInfo(self.vrs_names)
        self.vr_intfs = self.drive_data['vr_intfs']
        self.bgp_asn_red = 100
        self.nbr_asn_red = 100
        self.bgp_asn_default = 200
        self.nbr_asn_default = 200
        # self.ecvb_lan2_ip = self.drive_data['neighbors'][2]  # '<redacted-ip>'
        # self.ecva_wan2_ip = self.drive_data['neighbors'][3]  # '<redacted-ip>'

        self.ospf_on_vr = {
            '5': {  # VR6
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[5],  # VR6
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area]
                ]
            },
            '4': {  # VR5
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[4],  # VR5
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecva_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area]
                ]
            }
        }


    def test_00_aa_subnet_share_routemap_suite_setup(self):
        self.init()
        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")

        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                               "2": {"name": "INET1", "active": True, "topology": 0},
                               "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0},
                               "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                               "5": {"name": "Data", "active": True, "topology": 0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs)
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels, vrfs=self.ecvb_vrfs)
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0], self.sps[1]])


        self.step.genInfo("Configure OSPF on VR5 and VR6")
        self.removeOspfBGPOnVRs([self.vrs[4], self.vrs[5]], rm_type='ospf')
        time.sleep(15)
        self.configOspfOnVR()
        self.step.genInfo("Configure BGP on VR1 and VR3")
        self.removeOspfBGPOnVRs([self.vrs[0], self.vrs[2]], rm_type='bgp')
        self.configBgpOnVR(self.vrs[2], self.ecvb_lan_ips[2])
        self.configBgpOnVR(self.vrs[0], self.ecva_wan_ips[2], vr_asn=200, remote_as=200)

        self.step.genInfo("Configure OSPF on appliance B Red segment and VR6")
        self.disableOspf(self.sps[1], self.red_segment)
        # self.deleteOspfInterface(self.sps[1], self.red_segment)
        # self.deleteAreas(self.sps[1], self.red_segment)
        self.configOspf(self.sps[1], segment=self.red_segment, rtr_id=self.routerId)
        self.addArea(self.sps[1], segment=self.red_segment)
        self.addOspfInterface(self.sps[1], self.ecvb_intfs[3], segment=self.red_segment)  # lan1

        self.step.genInfo("Configure OSPF on appliance A default segment and VR5")
        # self.deleteOspfInterface(self.sps[0], self.default_segment)
        # self.deleteAreas(self.sps[0], self.default_segment)
        self.disableOspf(self.sps[0], self.default_segment)
        self.configOspf(self.sps[0], segment=self.default_segment, rtr_id=self.routerId)
        self.addArea(self.sps[0], segment=self.default_segment)
        self.addOspfInterface(self.sps[0], self.ecva_intfs[4], segment=self.default_segment)  # lan1

        assert_true(self.isOspfNeighborsStateFull(self.sps[0], segment=self.default_segment, neighbors=[self.vr_g1_ips[4]]))
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], segment=self.red_segment, neighbors=[self.vr_g1_ips[5]]))

        self.step.genInfo("Configure BGP on appliance B Red segment and VR3")
        self.disableBgp(self.sps[1], self.red_segment)
        self.configBgp(self.sps[1], segment=self.red_segment, asn=self.bgp_asn_red, rtr_id=self.routerId, graceful_restart=True)
        self.addBgpPeer(self.sps[1], segment=self.red_segment, peer_ip=self.vr_g1_ips[2], peer_asn=self.nbr_asn_red)  # VR3

        self.step.genInfo("Configure BGP on appliance A default segment and VR1")
        self.disableBgp(self.sps[0], self.default_segment)
        self.configBgp(self.sps[0], segment=self.default_segment, asn=self.bgp_asn_default, rtr_id=self.routerId, graceful_restart=True)
        self.addBgpPeer(self.sps[0], segment=self.default_segment, peer_ip=self.vr_g1_ips[0], peer_asn=self.nbr_asn_default)  # VR1

        assert_true(self.isBgpPeersStateEstablished(self.sps[1], segment=self.red_segment, peers=[self.vr_g1_ips[2]]))
        assert_true(self.isBgpPeersStateEstablished(self.sps[0], segment=self.default_segment, peers=[self.vr_g1_ips[0]]))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




