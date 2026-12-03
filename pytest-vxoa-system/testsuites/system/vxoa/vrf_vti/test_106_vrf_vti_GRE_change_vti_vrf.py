import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_gre_change_vti_vrf
]
class TestVRFVTIGREChangeVTIVrf(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-59753 :Testcase to check vrf vti GRE after Changing VTI31 From Default to Red VRF & Verify Traffic.
		VRF,VTI,GRE,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_106_vrf_vti_gre_change_vti_vrf(self):

        self.step.genStep("############ Change VRF of VTI31 on ecva from Default to Red #########")



        self.step.genInfo("############ Configuring VTI31 on ECVA ############")

        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=self.vti_ip_appliance[1], ipsec_tunnel="GRE_VR3",
                                   vrf_name=self.Non_Def_vrf_names[0],
                                   vti_interface="vti31", interface_type="wan", zone_name="Default")

        time.sleep(35)

        self.step.genInfo("############ Verifing VTI31 on ECVA ############")

        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti31", ip_address=self.vti_ip_appliance[1])

        self.step.genInfo("#############Configuring BGP on ECVA Red VRF ##########")

        data = {"asn": self.bgp_asn_no[0], 'rtr_id': self.bgp_router_id[0]}

        self.configbgp(self.sps[0], vrfname=self.Non_Def_vrf_names[0], **data)

        self.step.genInfo("#############Adding BGP Neighbor on ECVA Red VRF ##########")

        data = {"n_ip": self.vti_ip_vr[1], "lcl_interface": "vti31", "remote_as": 300}

        self.ConfigBGPNeighbour(self.sps[0], vrfname=self.Non_Def_vrf_names[0], **data)

        self.step.genInfo("############## Configuring BGP on VR3 ##############")

        self.configBGPVR(session=self.vrs[2]["vr_sess"], neighbor=self.vti_ip_appliance[1], asn=300,
                         from_interface='tunnel1',
                         via_loopback=False, remote_asn=int(self.bgp_asn_no[0]))

        # # Add static route to BGP Neighbor via Tunnel1

        self.step.genInfo("########## Add static route to BGP Neighbor via Tunnel1 on VR3#############")

        # on VR1

        cmd_list = ["conf t",
                    "ip route " + self.vti_ip_nw[1] + " 255.255.255.0 tunnel1",
                    "end"]

        self.configVR(self.vrs[2]['vr_sess'], cmd_list)

        self.step.genInfo(
            "########## Add static route to BGP Neighbor in Red VRF via Tunnel1 on ECVA #############")

        self.add_route_vrf(sps=[self.sps[0]], prefix=self.vti_ip_vr[1] + "/32", nexthop=self.vti_ip_appliance[1],
                           interface="vti31", metric=50, dir="ANY", vrf=self.Non_Def_vrf_names[0])

        self.step.genInfo("############## Verifing BGP Status on Red VRF #############")

        time.sleep(75)

        self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name=self.Non_Def_vrf_names[0],
                               exp_state='Established')

        self.step.genStep("######### Change ECVB Lan0 Segment Blue to Red ###########")

        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True, interfaces=["lan0"], vrfs=["Red"])

        self.step.genStep("######### Red LAN VTI to Red LAN Segment OverSDWAN ##########")

        self.sendallTraffic(src=self.traffic_dst1, dst=self.traffic_src3, ping=True, src_type='tg', dst_type='tg')

        Red_id = self.get_segment_id(self.Non_Def_vrf_names[0])

        value = self.Non_Def_vrf_names[0] + ' (' + str(Red_id) + ')'

        self.step.genInfo("value %s" % (value))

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
             'value': "Catchall",
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.tg_ip[3], dst_ip=self.tg_ip[2], expected_flow_details=
            expected_flow_details, port='0', sp=self.sps[1], multiple_details=True),
            "Intra Segment Red LAN VTI to Red LAN Over SDWAN")

        # #


