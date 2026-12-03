import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_internal_subnets,
    pytest.mark.test_04_ipv6_segmentation_internal_subnets_consider_non_default_routes
]
class Test_04_ipv6_segmentation_internal_subnets_consider_non_default_routes(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:Verify internal v6 address list and add/remove verify,
    Description:Add/Delete an IPv6 address and verify that it gets added to default and non-default segment
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
          steps:
        1. Add suitable labe;s.
        2. Crate BIO and apply.
        3. Enable condiser non default option on internal subnet page.
        4. add route with some ipv6.v4 to the appliance.
        5. Send traffic to ip added in step 4 and check that they are considered as internal.

    """

    def setUp(self):
        self.init()
        self.internal_v6_subnets  = self.drive_data['internal_v6_subnets']
        self.public_v6_subnets = self.drive_data['unicast_internet_ips']
        self.step.genStep("Get the internal subnets in gms config")
        self.data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.wan_intfs = ['wan0', 'wan1']
        self.labels = ["MPLS1", "INET1"]
        self.internet_ips = self.drive_data['internet_ips']
        self.nexthop_ips = [self.tb_params["WANEM1-ETH1-V6"], self.tb_params["WANEM1-ETH1"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1"], self.internet_ips[1]]
        self.flow_ips = [self.tb_params["TGA1-ETH1-V6"], self.internet_ips[0],self.tb_params["TGA2-ETH1-V6"]]
        # self.flow_ips_1 = [self.tb_params["TGA1-ETH1-V6"], self.tb_params["TGB1-ETH1-V6"]]
        self.ifname= 'wan0'
        self.sub_interfaces = [
            {"phy_interface": self.wan_intfs[1],
             "vrf": self.vrf[2],
             "label": "INET2",
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms,label_ids))


    def test_04_ipv6_segmentation_internal_subnets_consider_non_default_routes(self):
        self.update_deployment_profile_vrf(sp=self.sps[0],all_update=False,
                                           interfaces=self.wan_intfs,  label_update=True, labels=self.labels)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces,
                                           interfaces=[self.wan_intfs[1]], label_update=True, labels=["INET2"])
        self.update_deployment_profile_vrf(sp=self.sps[1],all_update=False,
                                           interfaces=self.wan_intfs, label_update=True, labels=self.labels)

        self.addSecurityPolicy_vrf(src_segment=self.vrf[0])
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": [self.label_dict["MPLS1"]], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": ["2","6"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        self.spsessions[0].execute('subnet %s nexthop %s' % (self.public_v6_subnets[0],self.nexthop_ips[0]))
        self.spsessions[0].execute('subnet %s nexthop %s' % (self.internet_ips[1]+"/32",self.nexthop_ips[1]))
        time.sleep(120)
        self.sendallIPv6Traffic(src_ip=self.flow_ips[0], internet_ip=self.flow_ips[1], src=self.tgs[0],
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
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.abortv6Traffic(only_source=True)

        self.sendallTraffic(src_ip=self.flow_ips_1[0], internet_ip=self.flow_ips_1[1], src=self.tgs[0],
                            dst_type='internet')
        self.validate_ping_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()
        self.step.genStep("modify_internal_subnets")
        self.modify_internal_subnets(nonDefaultRoutes=True)
        time.sleep(90)
        nonDefaultRoutes = self.get_internal_subnets(nonDefaultRoutes=True)
        assert_true(nonDefaultRoutes)
        self.sendallIPv6Traffic(src_ip=self.flow_ips[0], internet_ip=self.flow_ips[1], src=self.tgs[0],
                                dst_type='internet')
        time.sleep(20)
        self._verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], sp=self.sps[0])
        self.sendallTraffic(src_ip=self.flow_ips_1[0], internet_ip=self.flow_ips_1[1], src=self.tgs[0],
                            dst_type='internet')
        time.sleep(20)
        self._verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], sp=self.sps[0])

    def tearDown(self):
        try:
            self.spsessions[0].execute('no subnet %s nexthop %s' % (self.public_v6_subnets[0], self.nexthop_ips[0]))
            self.spsessions[0].execute('no subnet %s nexthop %s' % (self.internet_ips[1] + "/32", self.nexthop_ips[1]))
            time.sleep(120)
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)
            self.removeBIO()
            self.abortv6Traffic(only_source=True)
            self.abortTraffic(only_source=True)
            self.resetFlows()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.restore_deployment()
            self.restore_deployment(sp=self.sps[1],deployment=self.deep_app2_deployment)
            pass


    def _verifyFlowDetail(self, src_ip=None, dst_ip=None, sp=None, port='0'):
        """
        Verify flow detail
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp


        # for i, port in enumerate(ports):
        #     assert_true(self.verifyFlowsCount(self.flow_count, ports=[port], src_ip=src_ip, dst_ip=dst_ip, sp=sp))
        assert_true(self.verifyFlowsCount(self.flow_count, ports=[port], src_ip=src_ip, dst_ip=dst_ip, sp=sp))
        act_details = self.getFlowDetailRest(port, self.flow_index, src_ip=src_ip, dst_ip=dst_ip, sp=sp)['Internet']
        self.step.genInfo("Flow should be marked as Internel, actual: %s, expected: %s." % (
            act_details['Internet']['SDWAN Fabric'], "Internal"))
        assert_true("Internal" in act_details['Internet']['SDWAN Fabric'])

