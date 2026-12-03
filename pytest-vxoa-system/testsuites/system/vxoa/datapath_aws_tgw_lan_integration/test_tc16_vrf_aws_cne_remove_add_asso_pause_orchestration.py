import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_tc16_vrf_aws_cne_remove_add_asso_pause_orchestration
]
class TestVrfAwsCneRemoveAddAssoPauseOrchestration(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-79891: Testcase to remove the  association & re-associate. Pause the Orchestration and observe that tunnels don’t train or come up. Verify that, upon resume association is successful and tunnels come up. Verify traffic, interface bring down/up tunnels should go down/up respectiverly.
    Testcase: Test_38, Test_43
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Created one Global network "GlobalNW_US" and created a policy to associate different region edge
    locations and segments
    1. Configure Segment & Zone association for default seg in ANM
    2. Click on Network Manager Association TAB of AWS Network Manager and associate CNEs.
        Associate Oregon and N Virginia CNEs with ECVD and ECVE respectively
    3. Pause orchestration for 300 sec and tunnels should not come up
    4. Verify the tunnels should not come until 300 sec
    5. Resume orchestration
    6. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    7. Verify VTI tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    8. Verify two BGP session established for network label configure in NM page
    9. Verify two CNE connection status are Up
    10. Verify two Third-party tunnels are Up for each label configuration
    Tear down
    11. Dissociate CNEs with ECVD and ECVE
    12. Verify the tunnels are deleted
    13. Verify VTI tunnels are deleted and tunnel count should be zero
    14. Remove Segment and Zone association
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc16_vrf_aws_cne_remove_add_asso_pause_orchestration(self):
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp3, self.sp4], vrf=self.default_seg, add_local_wan=False)
        aws_cne_segment = [self.default_seg]
        aws_tgw_rtb = [self.tgw_oreg_rtb, self.tgw_virg_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb=aws_tgw_rtb, aws_cne_segment=aws_cne_segment)

        self.cne_global_nw_west_2_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_US_id,
                                                            self.core_network_GlobalNW_US_id, self.region_us_west_2)
        self.cne_global_nw_east_1_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_US_id,
                                                            self.core_network_GlobalNW_US_id, self.region_us_east_1)
        nepks = [self.nepk3, self.nepk4]
        cne_ids = [[self.cne_global_nw_west_2_id], [self.cne_global_nw_east_1_id]]
        self.configure_tp_aws_tgw_association(nepks=nepks, cnes=cne_ids)
        time.sleep(30)

        self.pause_orchestration()
        self.verify_orchestration_stopped(self.nepk3)
        self.pause_orchestration(flag=False)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-oregon-sqa_TGW_Primary_1
        sp3_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_west_2,
                                                              self.label_Voice, self.default_seg)
        sp3_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_west_2,
                                                              self.label_Voice, self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_1)

        # ThirdParty_AWS_transit-gateway-n-virginia-sqa_TGW_Primary_1
        sp4_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_east_1, self.label_Voice,
                                                              self.default_seg)
        sp4_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_east_1, self.label_Voice,
                                                              self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_1)

        self.change_app_int_status(sp=self.sp3, intf="lan0", status="down")
        time.sleep(30)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_0, state="down")
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_1, state="down")
        self.change_app_int_status(sp=self.sp3, intf="lan0", status="up")

        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_1)

    def tearDown(self):
        self.remove_tp_aws_tgw_association(nepks=[self.nepk3, self.nepk4])
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, tun_count=0)
        time.sleep(30)
        self.delete_tp_aws_tgw_segment_zone_association()
