import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp
import re

pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_TE_941_TE_951
]
class TestVRFVTIGRETE941TE951(SystemVxoaVRFVTITemp,TestCase):
    """
     VXOA-62502 :Testcase for TE-951 - Checking if No community string is present in show ip bgp <neighbor> command without community
       configuration.
      Testcase for TE_941 - To verify route policy is adhered in case multiple routes are present via for same destination.
      One via VTI, Overlay & Passthrough.
 		VRF,VTI,GRE,BGP,Routing,RoutePolicy
    author: Nithya Veluswamy
    """
    def createRoutePolicy(self,tunnel):
        self.delete_route_map_cli(self.sps[0])
        self.spsessions[0].execute(("route-map map1 10 match matchstr src_ip:" + lab_credentials.get('ip_1632') + "/24,dst_ip:" + lab_credentials.get('ip_1635') + "/24"))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % tunnel)

    def add_delete_community_bgp_ob_routrmap(self,spsession,add="yes"):
        if add is "yes":
            cmd_lst = ["conf t",
                       "rtmap default_rtmap_bgp_outbound_br 1 enable",
                       "rtmap default_rtmap_bgp_outbound_br 1 set setstr bgp_community:1234:1234,action:permit",
                       'rtmap default_rtmap_bgp_outbound_br 1 match matchstr src_proto:local',
                       'write memory'
                       ]
        else:
            cmd_lst = ['conf t',
                       'no rtmap default_rtmap_bgp_outbound_br 1',
                       'write memory']

        list(map(lambda x: spsession.execute(x), cmd_lst))

    def test_107_TE_941_TE_951(self):
        try:
            self.step.genStep("##########  ############")

            self.step.genStep("########## Delete Route Policies if any on ECVA ############")
            self.delete_route_map_cli(self.sps[0])

            self.step.genInfo("Testcase to verify TE-951")
            show_ip_bgp_neighbor_op = self.vrs[0]['vr_sess'].execute("show ip bgp %s" % self.vti_ip_appliance[0])
            self.step.genInfo(show_ip_bgp_neighbor_op)

            self.step.genStep("########## Remove Community Config rule frm ECVA BGP Routemap if any ############")
            self.add_delete_community_bgp_ob_routrmap(spsession=self.spsessions[0],add="no")

            time.sleep(25)

            self.step.genStep("########## Verify if there is no community string ############")
            assert_true("Origin" in show_ip_bgp_neighbor_op and "Community" not in show_ip_bgp_neighbor_op)

            self.step.genStep("########## Configure BGP community to Local/Static Route in ECVA BGP Routemap ############")

            self.add_delete_community_bgp_ob_routrmap(spsession=self.spsessions[0])

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(60)

            self.step.genStep("########## Set bgp community string Format as new-format  ############")
            cmd_lst =['conf t','ip bgp-community new-format',"end"]
            list(map(lambda x: self.vrs[0]['vr_sess'].execute(x), cmd_lst))

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(60)

            show_ip_bgp_neighbor_op = self.vrs[0]['vr_sess'].execute("show ip bgp %s" % self.vti_ip_appliance[0])
            self.step.genInfo(show_ip_bgp_neighbor_op)

            self.step.genStep("########## Verify if Community 1234:1234 is present in show output ############")
            assert_true("Origin" in show_ip_bgp_neighbor_op and "Community: 1234:1234" in show_ip_bgp_neighbor_op)

            self.step.genStep("########## Remove Community Config rule frm ECVA BGP Routemap  ############")
            self.add_delete_community_bgp_ob_routrmap(spsession=self.spsessions[0],add="no")

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(60)
            show_ip_bgp_neighbor_op = self.vrs[0]['vr_sess'].execute("show ip bgp %s" % self.vti_ip_appliance[0])
            self.step.genInfo(show_ip_bgp_neighbor_op)

            self.step.genStep("########## Verify if community string is removed after the Rule deletion from BGP Routemap on ECVA   ############")
            assert_true("Origin" in show_ip_bgp_neighbor_op and "Community:" not in show_ip_bgp_neighbor_op)

            self.step.genInfo("Testcase to verify TE-941")

            self.step.genStep("########## Change Lan0 VRF on ECVA to Default ############")

            self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, interfaces=["lan0"], vrfs=["Default"])

            self.step.genStep("########## Change Lan0 VRF on ECVB to Default ############")

            self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True, interfaces=["lan0"], vrfs=["Default"])

            self.step.genStep("########## Create loopback interface with TGB ip on VR3 ############")

            cmd_list = ["conf t",
                        "interface loopback 1",
                        ("ip address " + lab_credentials.get('ip_1636') + " 255.255.255.0"),
                        "end"]

            self.configVR(self.vrs[0]['vr_sess'],cmd_list)

            self.step.genStep("########## Wait for Routes to Sync on ECVA ############")
            time.sleep(200)



            self.step.genStep("########## Verify Traffic from Default LAN Segment TG to Default LAN Segment TG Over SDWAN #########")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1,ping=True, src_type='tg', dst_type='tg')

            Def_id = self.get_segment_id("Default")

            value = "Default" + ' (' + str(Def_id) + ')'

            self.step.genStep("value %s" % (value))

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Overlay',
                 'value': 'Catchall'
                 }
            ]

            assert_true(
                self.verifyFlowDetail(src_ip=self.tg_ip[0], dst_ip=self.tg_ip[3], expected_flow_details=
                expected_flow_details, port='0',sp=self.sps[0], multiple_details=True), "Intra Segment Default LAN Segment to Default LAN Segment Over SDWAN")


            self.dst_sess2.execute("killall -9 ping")

            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")

            self.step.genStep("########## Removing Overlay from ECVA & ECVB ############")
            self.gmsrest.removeApplyOverlay()

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(200)

            self.step.genStep("########## Verify Traffic from Default LAN Segment TG to Default LAN Segment TG Over SDWAN #########")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1,ping=True, src_type='tg', dst_type='tg')

            Def_id = self.get_segment_id("Default")

            value = "Default" + ' (' + str(Def_id) + ')'

            self.step.genStep("value %s" % (value))

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': 'GRE_VR3'
                 }
            ]

            assert_true(
                self.verifyFlowDetail(src_ip=self.tg_ip[0], dst_ip=self.tg_ip[3], expected_flow_details=
                expected_flow_details, port='0',sp=self.sps[0], multiple_details=True), "Intra Segment Default LAN Segment to Default LAN Segment Over SDWAN")

            self.dst_sess2.execute("killall -9 ping")

            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")

            self.step.genStep("########## Apply Overlay ############")
            self.applyBIO()

            self.step.genStep("########## Create RoutePolicy to Divert traffic to Passthrough ############")

            show_tunnels = self.spsessions[0].execute("show tunnel")
            show_tunnes_list = show_tunnels.split("/n")
            for stl in show_tunnes_list:
                pass_tunnel = re.findall("Passthrough_MPLS1_Catchall\((\S+)\)",stl)
                self.step.genInfo(pass_tunnel[0])
            self.createRoutePolicy(pass_tunnel[0])

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(200)

            self.step.genStep("########## Verify Traffic from Default LAN Segment TG to Default LAN Segment TG Over SDWAN #########")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1,ping=True, src_type='tg', dst_type='tg')

            Def_id = self.get_segment_id("Default")

            value = "Default" + ' (' + str(Def_id) + ')'

            self.step.genStep("value %s" % (value))

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Tx Action',
                 'value': "Passthrough_MPLS1_Catchall"
                 }
            ]

            assert_true(
                self.verifyFlowDetail(src_ip=self.tg_ip[0], dst_ip=self.tg_ip[3], expected_flow_details=
                expected_flow_details, port='0',sp=self.sps[0], multiple_details=True), "Intra Segment Default LAN Segment to Default LAN Segment Over SDWAN")


            self.step.genStep("########## Remove Route Policy to divert Traffic to Passthrough ############")

            self.delete_route_map_cli(self.sps[0])

            self.step.genStep("########## WAIT FOR 20 SEC ############")
            time.sleep(200)

            self.step.genStep("########## Verify Traffic from Default LAN Segment TG to Default LAN Segment TG Over SDWAN #########")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1,ping=True, src_type='tg', dst_type='tg')

            Def_id = self.get_segment_id("Default")

            value = "Default" + ' (' + str(Def_id) + ')'

            self.step.genStep("value %s" % (value))

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': value
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Overlay',
                 'value': 'Catchall'
                 }
            ]

            assert_true(
                self.verifyFlowDetail(src_ip=self.tg_ip[0], dst_ip=self.tg_ip[3], expected_flow_details=
                expected_flow_details, port='0',sp=self.sps[0], multiple_details=True), "Intra Segment Default LAN Segment to Default LAN Segment Over SDWAN")


            self.dst_sess2.execute("killall -9 ping")

            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")

        except Exception as e:
            self.step.genInfo("Failure Reason : %s" % e)

        finally:
            # self.step.genStep("########## Delete Route Policies if any on ECVA ############")
            # self.delete_route_map_cli(self.sps[0])

            self.step.genStep("########## Remove Community Config rule frm ECVA BGP Routemap if any ############")
            self.add_delete_community_bgp_ob_routrmap(spsession=self.spsessions[0], add="no")


    def tearDown_Case(self):

        self.applyBIO()

        self.step.genStep("########## Remove Route Policy to divert Traffic to Passthrough ############")

        self.delete_route_map_cli(self.sps[0])

        self.step.genStep("########## Delete loopback interface with TGB ip on VR3 ############")

        cmd_list = ["conf t",
                "interface loopback 1",
                ("no ip address " + lab_credentials.get('ip_1636') + " 255.255.255.0"),
                "end"]

        self.configVR(self.vrs[0]['vr_sess'],cmd_list)











