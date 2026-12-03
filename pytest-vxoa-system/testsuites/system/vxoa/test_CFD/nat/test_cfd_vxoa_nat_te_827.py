import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_NAT_TE827_temp import SystemVxoaNATTE827Temp

pytestmark = [
    pytest.mark.test_cfd_vxoa_nat,
    pytest.mark.test_cfd_vxoa_nat_te_827,
    pytest.mark.test_cfd_vxoa_nat_te_827_mini_regression,
    pytest.mark.test_cfd_vxoa_nat_te_827_main_regression
]
class TestCfdVxoaNatTe827(SystemVxoaNATTE827Temp, TestCase):
    """
    VXOA-61641: Test for checking TE-827: VXOA-60529: LAN SNAT flows no longer classified as internet resulting in flow being dropped.
    Features: CFD, NAT, BIO, SNAT, internet
    author: Anil Rao

    1. Open BIO configuration on Orchestrator and remove <redacted-ip>/8 from the Internal subnets add only LAN IP subnet in Internal subnet tab.
    2. Configure Inbound port forwarding on Orchestrator by adding a rule. Dest IP - WAN IP (INET), Translated IP - (TG IP)
    3. Create a NAT Pool in the NAT tab. IP address in the NAT Pool will be (LAN Interface IP/32)
    4. Configure a NAT rule on the appliance. Source IP - (WANEM MGMT IP) As i am trying SSH from WANEM to TG IP
    5. Now try to ssh from WANEM to the WAN IP address (INET) of the appliance. Observe the flow details.
    """

    def init(self):
        self.dest_port = "0-65535"
        self.target_port = "0-65535"
        self.protocol = "any"
        self.username = "root"
        self.password = lab_credentials.get('root_password')
        self.src_segment = "Default"
        self.dst_segment = "Default"
        self.zones = ["Default"]

    def test_cfd_vxoa_nat_te_827(self):
        self.step.genStep("Verify that if vrf is already enabled. If enabled, disable vrf")
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] == True:
            self.step.genInfo("VRF is enabled, disable VRF")
            self.disable_vrf()
        else:
            self.step.genInfo("VRF is not enabled")
        self.set_label()
        self.enableSubnetSharing_sps(self.sps)
        self.update_deployment_profile(self.sp1) # This is called to set labels, fwmodes and zones on interfaces
        self.update_deployment_profile(self.sp2) # This is called to set labels, fwmodes and zones on interfaces
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])[0]
        self.INET1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][2]])[0]
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])

        self.step.genStep(("Remove " + lab_credentials.get('ip_0449') + "/8 network from internal subnet and add lan0 subnet of ECVA to internal subnet"))
        self.modify_internal_subnets(value="ipv4", subnet_to_add=self.ecva_lan0_nw, subnet_to_remove=self.internal_nw_10)
        self.step.genStep("Configure Inbound port forwarding on Orchestrator by adding a rule. Dest IP - WAN IP (INET), Translated IP - (TG IP)")
        self.add_ipf_rule(sp=self.sp1, dst_subnet=self.ecva_wan1_ip+"/32", dst_port=self.dest_port, protocol=self.protocol, target_ip=self.flow_dst_ip, target_port=self.target_port)
        self.step.genStep("Create a NAT Pool in the NAT tab. IP address in the NAT Pool will be (LAN Interface IP/32)")
        self.create_nat_pool(sp=self.sp1, direction="inbound", name="Test", subnet=self.ecva_lan0_ip+"/32", comment="Automation")
        self.step.genStep("Configure a NAT rule on the appliance. Source IP - (WANEM MGMT IP) for SSH from WANEM to TG IP")
        self.create_nat_rule(sp=self.sp1, src_subnet=self.wanem_mgmt_ip+"/32", comment="Automation")
        self.step.genStep("Delete NAT rule on the appliance")
        self.delete_nat_rule(sp=self.sp1)
        self.step.genStep("Again configure a NAT rule on the appliance. Source IP - (WANEM MGMT IP) for SSH from WANEM to TG IP")
        self.create_nat_rule(sp=self.sp1, src_subnet=self.wanem_mgmt_ip + "/32", comment="Automation")
        self.step.genStep("Now try to ssh from WANEM to the WAN IP address (INET) of the appliance. Observe the flow details.")

        try:
            self.wanem_sess.sendline("rm -rf /root/.ssh/known_hosts")
            self.wanem_sess.sendline("sshpass -p {1} ssh -o StrictHostKeyChecking=no {0}@{2}".format(self.username, self.password, self.ecva_wan1_ip))
#            self.wanem_sess.expect(r'\[?{0}@{1}\s?\S+\]?\#?'.format(self.username, self.traffic_src), timeout=120)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Verify the NAT flow details in the Orchestrator")
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        expected_flow_seg_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_'+self.drive_data['all_wan_labels'][2]+'_'+self.drive_data['dep_interfaces'][1]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_'+self.drive_data['all_wan_labels'][2]+'_'+self.drive_data['dep_interfaces'][1]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': 'Ssh (port-protocol)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': 'Yes'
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
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT type',
             'value': 'source-nat'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT direction',
             'value': 'inbound'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.ecva_lan0_ip
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'Original IP',
             'value': self.wanem_mgmt_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT type',
             'value': 'dest-nat'
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT direction',
             'value': 'inbound'
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.ecva_wan1_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.flow_dst_ip
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.wanem_mgmt_ip, dst_ip=self.flow_dst_ip, sp=self.sp1, port=22,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep(("Remove lan0 subnet of ECVA from internal subnet and add " + lab_credentials.get('ip_0449') + "/8 network to internal subnet"))
            self.modify_internal_subnets(value="ipv4", subnet_to_add=self.internal_nw_10, subnet_to_remove=self.ecva_lan0_nw)
            self.removeBIO()
            self.step.genStep("Delete Inbound port forwarding on Orchestrator")
            self.del_ipf_rule(sp=self.sp1)
            self.step.genStep("Delete NAT rule on the appliance")
            self.delete_nat_rule(sp=self.sp1)
            self.step.genStep("Delete NAT Pool in the NAT tab")
            self.delete_nat_pool(sp=self.sp1)
            for wanem_sess in self.all_wanem_sess:
                wanem_sess.close()
            self.resetFlows(spsessions=[self.spsessions[0]])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)