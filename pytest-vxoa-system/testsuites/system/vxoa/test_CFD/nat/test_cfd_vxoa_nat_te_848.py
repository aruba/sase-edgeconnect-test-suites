import pytest
import lab_credentials
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_NAT_TE827_temp import SystemVxoaNATTE827Temp

pytestmark = [
    pytest.mark.test_cfd_vxoa_nat,
    pytest.mark.test_cfd_vxoa_nat_te_848,
    pytest.mark.test_cfd_vxoa_nat_te_848_mini_regression,
    pytest.mark.test_cfd_vxoa_nat_te_848_main_regression
]
class TestCfdVxoaNatTe848(SystemVxoaNATTE827Temp, TestCase):
    """
    VXOA-61642: Test for checking TE-848: VXOA-55367: NAT Policy not applying to interface correctly
    Features: CFD, NAT, BIO, SNAT, internet
    author: Anil Rao

    1. Add an interface label “lan1”, but you don’t need to assign that label to any lan interface on deployment page
    2. On NAT config page, add a rule with interface “lan0”. You can fill in other settings(protocol, source, …) based on your network setup.
    3. Verify that NAT rule configured on interface “lan0” applies to traffic with ingress lan0 only. Two ways to verify it:
       On appliance, run “tunbug nf7” (if 8.3.x image) or “tunbug nf9” (if 9.x image),
       and check if the rule showing here matches the rule you just configured from UI. Make sure the interface is correct
    4. Now modify current rule: change interface from “lan0” to “lan1”
    5. Run “tunbug nf9” or “tunbug nf7” again, you may notice that the rule is not changed at all

    """

    def init(self):
        self.dest_port = "0-65535"
        self.target_port = "0-65535"
        self.protocol = "any"
        self.username = "root"
        self.password = lab_credentials.get('root_password')
        self.src_segment = "Default"
        self.dst_segment = "Default"
        #self.zones = ["default"]
        self.zones = ["Default"]

    def test_cfd_vxoa_nat_te_848(self):
        self.step.genStep("Set labels in Orchestrator")
        self.set_label()
        self.step.genStep("Try to add lan label lan1 in Orchestrator")
        self.data={"wan":{"1":{"name":"MPLS1","active":'true',"topology":0}, "2":{"name":"INET1","active":'true',"topology":0},
                     "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS2","active":'true',"topology":0},
                     "7":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0},
                         "9":{"name":"lan0","active":'true',"topology":0}}}
        self.set_label(data=self.data)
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

        self.step.genStep("Create a NAT Pool in the NAT tab")
        self.create_nat_pool(sp=self.sp1, direction="outbound", name="Test", subnet=self.pool_ip+"/32", comment="Automation")
        self.step.genStep("Configure a NAT rule on the appliance. Source IP - tga datapath IP")
        self.create_nat_rule(sp=self.sp1, intf=self.dep_interfaces[3], src_subnet=self.flow_dst_ip+"/32", direction="outbound", comment="Automation")
        self.step.genStep("Verify the tunbug nf9 output to check lan1 in NAT rule")
        try:
            out = self.spsessions[0].execute("tunbug nf9")
            self.step.genStep("tunbug nf9 output: {}".format(out))
            assert_true(self.dep_interfaces[3] in out)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.step.genStep("Modify the NAT rule with lan0 interface")
        self.create_nat_rule(sp=self.sp1, intf=self.dep_interfaces[2], src_subnet=self.flow_dst_ip+"/32", direction="outbound", comment="Automation")
        self.step.genStep("Verify the tunbug nf9 output to check lan0 in NAT rule")
        try:
            out = self.spsessions[0].execute("tunbug nf9")
            self.step.genStep("tunbug nf9 output: {}".format(out))
            assert_true(self.dep_interfaces[2] in out)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.sendallTraffic(src=self.traffic_src, dst=self.traffic_dst, ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify the NAT flow details in the Orchestrator")

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        expected_flow_seg_details_sp1 = [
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
             'value': 'outbound'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.pool_ip
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'Original IP',
             'value': self.flow_dst_ip
             }]

        expected_flow_seg_details_sp2 = [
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
             }]
        assert_true(self.verifyFlowDetail(src_ip=self.pool_ip, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.pool_ip, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Set labels in Orchestrator")
            self.set_label()
            self.removeBIO()
            self.step.genStep("Delete NAT rule on the appliance")
            self.delete_nat_rule(sp=self.sp1)
            self.step.genStep("Delete NAT Pool in the NAT tab")
            self.delete_nat_pool(sp=self.sp1)
            for wanem_sess in self.all_wanem_sess:
                wanem_sess.close()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)