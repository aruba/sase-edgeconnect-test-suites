import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_09_OverlayAndBreakoutPolicy_WithZoneBasedFW
]
class Test_vrf_Bio_Map_09_OverlayAndBreakoutPolicy_WithZoneBasedFW(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56567:
    Verify Flow from Red to Blue segment on adding DNAT rule , zone based FW
    and Skipping Overlay on priority 1
    author: Natasha
    """

    def init(self):
        self.snat_ip = self.drive_data['snat_ip']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        tgs_name = [self.traffic_src2, self.traffic_dst1]
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator TGA2
        self.tgb = self.tgs[1]  # Traffic Generator TGB2

    def test_vrf_Bio_Map_09_OverlayAndBreakoutPolicy_WithZoneBasedFW(self):
        bioID = self.createBIO_vrf(count=2)
        segId = self.get_segment_id(segment="Red")
        self.step.genStep("Skip overlay (Prio 1) for Red Seg.")
        self.skipOverlay(str(segId), bioID[0])
        time.sleep(60)
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Blue", dst_ip=self.flow_dst_ip2)
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][2], src_segment="Red", dst_segment="Blue", action="allow")
        time.sleep(30)
        self.step.genStep("Fetch seg ID for Red and Blue")
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        dst_seg = "Blue" + " (" + str(self.get_segment_id(segment="Blue")) + ")"
        self.step.genStep("Send Traffic, ssh from TGA to TGB2 from Red to Blue Seg")
        self.tga['tgsess'].execute("sshpass -p %s ssh root@%s" % (lab_credentials.get('root_password'), self.tgb["datapath_ip"]))
        self.step.genStep(" Expected Flow SP2")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[1]
            },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[1]
            }
        ]
        time.sleep(50)
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=22, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Fetch Zones ID for Red and Blue")
        src_zone_id = self.get_zone_id_vrf(segment_name="Red", zone_name=self.drive_data['all_zones'][0])
        dst_zone_id = self.get_zone_id_vrf(segment_name="Blue", zone_name=self.drive_data['all_zones'][2])
        src_zone = self.drive_data['all_zones'][0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.drive_data['all_zones'][2] + " (" + str(dst_zone_id) + ")"
        map_name = self.drive_data['all_zones'][0] + " to " + self.drive_data['all_zones'][2] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        self.step.genStep(" Expected Flow SP1")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value': map_name
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Priority in Map',
             'value': self.dnat_rule_id[0]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map (ACL)',
             'value': '20003 (ACL: 1000)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'SrcVRF-specific overlays skipped as per policy',
             'value': 'Testol01'
             }
        ]
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=22,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.IncludeOverlay(str(segId))
        time.sleep(60)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("exit")
            self.resetFlows()
            for tg in self.tgs:
                tg.close()
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][2], src_segment="Red",
                                       dst_segment="Blue", action="deny")
            self.deleteIntersegment_DNAT(segment="Red")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)