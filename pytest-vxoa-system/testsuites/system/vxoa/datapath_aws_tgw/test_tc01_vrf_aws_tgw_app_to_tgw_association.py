import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_tc01_vrf_aws_tgw_app_to_tgw_association
]
class TestVrfAwsTgwAppToTgwAssociation(SystemVxoaAwsTgwTemp, TestCase):
    """
    VXOA-74779: Testcase to associate single TGW with the appliances
    Testcase: AWS_TGW_02
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    Pre-requisite: TGWs should be created on AWS. "TGW_Mumbai" is already created on AWS
    1. Configure VTI Global Pool, BGP Global Pool - this is configured in setup testcase
    2. Configure Primary and Backup interfaces. this is configured in setup testcase
    3. Apply Overlay. - this is configured and verified in setup testcase
    4. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "TGW_Mumbai" with ECVA and ECVB appliances
    5. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    6. Verify transit gateway connection status is Up
    7. Verify the BGP session established for network label configure in NM page
    8. Verify the Third-party tunnels are Up
    9. Dissociate "TGW_Mumbai" with ECVA and ECVB
    10. Verify the tunnels are deleted
    """

    def init(self):
        self.wan_labels_id = self.get_label_id()
        self.TGW_label_id = self.wan_labels_id[self.label_TGW]
        self.TGW2_label_id = self.wan_labels_id[self.label_TGW2]

    def test_tc01_vrf_aws_tgw_app_to_tgw_association(self):
        if self.beyond9500:
            nepks = [self.nepk1, self.nepk2]
            tgw_ids = [[self.tgw_mumbai_id], [self.tgw_mumbai_id]]
            self.configure_tp_aws_tgw_association(nepks=nepks, tgws=tgw_ids)
        else:
            nm_association_data = {self.tgw_mumbai_id: [self.nepk1, self.nepk2]}
            self.configure_tp_aws_tgw_association_9_4_x(data=nm_association_data)
        time.sleep(60)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=2)
        # self.verify_vti_cidr_subnets(self.nepk1, self.TGW2_label_id, tun_count=2)
        # self.verify_vti_cidr_subnets(self.nepk2, self.TGW2_label_id, tun_count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=1)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=1)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.TGW_label_id, count=2)
        self.verify_bgp_session_established(self.nepk2, self.TGW_label_id, count=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_Primary_0".format(self.tgw_mumbai_name, self.label_TGW)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_Primary_1".format(self.tgw_mumbai_name, self.label_TGW)
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp1_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp1_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')

    def tearDown(self):
        if self.beyond9500:
            self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        else:
            nm_association_data = {self.tgw_mumbai_id: []}
            self.configure_tp_aws_tgw_association_9_4_x(data=nm_association_data)
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=0)
        # self.verify_vti_cidr_subnets(self.nepk1, self.TGW2_label_id, tun_count=0)
        # self.verify_vti_cidr_subnets(self.nepk2, self.TGW2_label_id, tun_count=0)