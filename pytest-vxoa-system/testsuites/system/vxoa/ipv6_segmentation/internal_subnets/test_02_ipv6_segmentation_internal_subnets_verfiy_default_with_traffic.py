import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_internal_subnets,
    pytest.mark.test_02_ipv6_segmentation_internal_subnets_verfiy_default_with_traffic
]
class Test_02_ipv6_segmentation_internal_subnets_verfiy_default_with_traffic(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:Verify internal v6 address list and add/remove verify,
    Description:Add/Delete an IPv6 address and verify that it gets added to default and non-default segment
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1. Add suitable labe;s.
        2. Crate BIO and apply.
        3. Send traffic and verify that internal subnets are in effect.

    """

    def setUp(self):
        self.init()
        self.internal_v6_subnets  = self.drive_data['internal_v6_subnets']
        self.public_v6_subnets = self.drive_data['public_v6_subnets']
        self.step.genStep("Get the internal subnets in gms config")
        self.data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.wan_intfs = ['wan0','wan1']
        self.labels = ["MPLS1","INET1"]
        self.internet_ips = self.drive_data['internet_ips']
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1-V6"], self.tb_params["TGB1-ETH1-V6"],self.internet_ips[0]]
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms,label_ids))


    def test_02_ipv6_segmentation_internal_subnets_verfiy_default_with_traffic(self):
        self.update_deployment_profile_vrf(sp=self.sps[0],all_update=False,
                                           interfaces=self.wan_intfs,  label_update=True, labels=self.labels)
        self.update_deployment_profile_vrf(sp=self.sps[1],all_update=False,
                                           interfaces=self.wan_intfs, label_update=True, labels=self.labels)
        time.sleep(90)
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": [self.label_dict["MPLS1"],self.label_dict["INET1"]], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": ["2"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)
        self.step.genStep("Send traffic from TGA1 to TGB1 via overlay tunnel verify that it not shown as internet flow")
        self.sendallTraffic(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], src=self.tgs[0], dst=self.tgs[1])
        self.validate_ping_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             }
        ]

        assert_false(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.step.genStep("Send internet traffic and verify")
        self.sendallIPv6Traffic(src_ip=self.flow_ips_1[0], internet_ip=self.flow_ips_1[2], src=self.tgs[0],
                                dst_type='internet')
        time.sleep(20)
        self.validate_ping_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[2], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))


    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)
            self.removeBIO()
            self.step.genInfo("Waiting for internal subnets to get applied to appliances")
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.restore_deployment()
            self.restore_deployment(sp=self.sps[1],deployment=self.deep_app2_deployment)

