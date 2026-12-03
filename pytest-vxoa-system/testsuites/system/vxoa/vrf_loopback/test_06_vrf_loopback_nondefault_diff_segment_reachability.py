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
    pytest.mark.test_vrf_loopback_nondef_diff_segment_reachability
]

class TestVrfLoopbackNondefaultDiffSegmentReachability(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56329:Testcase to check vrf loopback rechability across nondef different segment.
		Keywords:VRF,SDWAN,ZONE,Loopback
    author:Nithya Veluswamy
    """
    def test_VrfLoopbackNondefaultDiffSegmentReachability(self):

        self.init2()

        vrf1 = 'Red'
        vrf2 = 'Black'

        # ------------------------Change VRF of LAN0 Interface on Deployment Page to Red & Black VRF

        self.step.genStep("Change VRF of LAN0 Interface on Deployment Page to ECVA default & ECVB Black VRF ")

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Red'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Black'])

        time.sleep(40)

        # ------------------------Create Intersegment Routing DNAT Rule

        self.inter_vrf_DNAT_addrule(source_segment_id=self.vrf_name_id_map['Red'], dest_ip=self.loopback_ip_map['lo18'],
                                    dest_segment_id=self.vrf_name_id_map['Black'])

        self.inter_vrf_DNAT_addrule(source_segment_id=self.vrf_name_id_map['Black'],
                                    dest_ip=self.loopback_ip_map['lo13'], dest_segment_id=self.vrf_name_id_map['Red'])

        self.addSecurityPolicy_vrf(src_segment='Red', dst_segment='Black', src_zone='Default', dst_zone='Default')
        self.addSecurityPolicy_vrf(src_segment='Black', dst_segment='Red', src_zone='Default', dst_zone='Default')

        time.sleep(40)

        value1 = vrf1 + ' (' + str(self.vrf_name_id_map[vrf1]) + ')'

        value2 = vrf2 + ' (' + str(self.vrf_name_id_map[vrf2]) + ')'

        self.step.genInfo("value1 %s %s" % (value1,value2))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value1
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value2
             }
        ]

        self.sendallTraffic(src=self.tg_names[0], src_type='tg', dst_type='internet',
                            internet_ip=self.loopback_ip_map['lo17'], ping=True)

        assert_true(self.verifyFlowDetail(src_ip=self.tga_ip, dst_ip= self.loopback_ip_map['lo17'], expected_flow_details=
        expected_flow_details, sp=self.sps, port=self.port, multiple_details=True))


        self.sendallTraffic(src=self.tg_names[1],src_type='tg',dst_type='internet',internet_ip=self.loopback_ip_map['lo13'],ping=True)

        #assert_true(self.verifyFlowDetail(src_ip=self.tga_ip, dst_ip=self.loopback_ip_map['lo13'], expected_flow_details=
        #expected_flow_details, sp=self.sps, port=self.port, multiple_details=True))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value2
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value1
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.tgb_ip, dst_ip=self.loopback_ip_map['lo13'], expected_flow_details=
            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True),"Inter Segment Reachability Verification Failed")

        self.step.genStep("Inter Segment Reachability Verification Passed")

        self.tgs[0].execute("killall -9 ping")
        self.tgs[1].execute("killall -9 ping")




