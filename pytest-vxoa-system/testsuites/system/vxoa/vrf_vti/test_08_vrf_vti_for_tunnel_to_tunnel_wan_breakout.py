import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_08_vrf_vti_for_tunnel_to_tunnel_wan_breakout
]
class TestVRFVTITunnelToTunnelWANBreakout(SystemVxoaVRFVTITemp,TestCase):
    """
        VXOA-:Testcase for TE-1321 3rd Party IPSec to Local Breakout Hairpin wan to wan from Tunnel to Tunnel..
	    Features:VTI,IPSEC,Routing
        author: Jkumar
        steps:
        1.Create ipsec tunnel and VTI.
        2.Enable BGP on VTI and on VR.
        3.ping from WAN side ipsec tunnel and destination should be beyond the wan side ipsec tunnel.
        4.verify hairpin flows.
    """

    def test_08_vrf_vti_for_tunnel_to_tunnel_wan_breakout(self):
        #######################################################
        ######### ECVA  CONFIGURATION #########################
        #######################################################
        self.permitBGPinDefaultRouteMap(self.sps)

        # Create IPSEC_VR1 & VTI1

        self.step.genStep("############ Configuring IPSEC_VR1 on VR1 ############")

        self.configCryptoVR(self.vrs[0]['vr_sess'],self.VR1_G1, self.ecva_wan2, self.ipsec_password,self.appliances[0])

        self.configIpsecTunnelVR(self.vrs[0]['vr_sess'], 'tunnel1', self.vti_ip_vr[0], self.VR1_G1, self.ecva_wan2)



        self.step.genStep("############ Configuring IPSEC_VR1 on ECVA ############")

        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name="IPSEC_VR1", s_ip=self.ecva_wan2,
                                  d_ip=self.VR1_G1, key=self.ipsec_password)

        time.sleep(15)

        self.step.genStep("######### Verifing IPSEC Tunnel IPSEC_VR1 #########")

        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel="IPSEC_VR1")


        self.step.genStep("############ Configuring VTI11 on ECVA ############")

        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=self.vti_ip_appliance[0], ipsec_tunnel="IPSEC_VR1",
                                   vrf_name="Default",
                                   vti_interface="vti11", interface_type="wan", zone_name="Default")

        time.sleep(25)

        self.step.genStep("######### Verifing VTI11 on ECVA #########")
        self.step.genStep("")

        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti11", ip_address=self.vti_ip_appliance[0])


        self.step.genStep("#############Configuring BGP on ECVA  ##########")

        #Add BGP Neighbors on ECVA

        data = {"asn": self.bgp_asn_no[0], 'rtr_id': self.bgp_router_id[1]}

        self.configbgp(self.sps[0], vrfname="Default", **data)


        self.step.genStep("#############Adding BGP Neighbor on ECVA Red VRF ##########")

        data = {"n_ip": self.vti_ip_vr[0], "lcl_interface": "vti11", "remote_as": 100}

        self.ConfigBGPNeighbour(self.sps[0], vrfname="Default", **data)


        self.step.genStep("############## Configuring BGP on VR1 ##############")


        self.configBGPVR(session=self.vrs[0]["vr_sess"], neighbor=self.vti_ip_appliance[0], asn=100, from_interface='tunnel1',
                                        via_loopback=False, remote_asn=int(self.bgp_asn_no[0]))


        # # Add static route to BGP Neighbor via Tunnel1

        self.step.genStep("########## Add static route to BGP Neighbor via Tunnel1 on VR1#############")

        #on VR1

        cmd_list = ["conf t",
                    "ip route "+self.vti_ip_nw[0]+(" 255.255.255.0 tunnel1"),
                    "end"]

        self.configVR(self.vrs[0]['vr_sess'],cmd_list)

        self.step.genStep("########## Add static route to BGP Neighbor in Red VRF via Tunnel1 on ECVA #############")

        self.add_route_vrf(sps=[self.sps[0]], prefix=self.vti_ip_vr[0]+"/32", nexthop=self.vti_ip_appliance[0],
                           interface="vti11", metric=50, dir="ANY", vrf="Default")

        self.step.genStep("############## Verifing BGP Status on vti11#############")

        time.sleep(100)

        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[0], appliance=self.spsessions[0],
                               vrf_name="Default",
                               exp_state='Established'))


        # ^***********************---------------*************

        # Add Static Route on ecva For <redacted-ip>/24 IPSEC REachability

        self.step.genStep(("########### Add Static Route on ecva For " + lab_credentials.get('ip_1860') + "/24 IPSEC REachability ###########"))
        subnet = self.vti_subnet[0]

        nh = self.VR2_G1

        self.spsessions[0].execute('subnet %s nexthop %s' % (subnet, nh))



        # Add Static route on VR3 for <redacted-ip>/24 IPSEC Reacabilty

        self.step.genStep(("#############Add Static route on VR3 for " + lab_credentials.get('ip_1858') + "/24 IPSEC Reachability ############"))

        nh = self.VR2_G2
        nw = self.ecva_wan3

        cmd_list = ["conf t",
                    "ip route " + nw + (" 255.255.255.255 ") + nh,
                    "end"]

        self.configVR(self.vrs[2]['vr_sess'], cmd_list)


        # Create IPSEC_VR3 & VTI3

        self.step.genStep("############ Configuring IPSEC_VR3 on VR3 ############")


        self.configCryptoVR(self.vrs[2]['vr_sess'], self.VR3_G1, self.ecva_wan2,self.ipsec_password , self.appliances[0])

        self.configIpsecTunnelVR(self.vrs[2]['vr_sess'], 'tunnel1', self.vti_ip_vr[1], self.VR3_G1, self.ecva_wan3)



        self.step.genStep("############ Configuring IPSEC_VR3 on ECVA ############")

        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name="IPSEC_VR3", s_ip=self.ecva_wan3,
                                 d_ip=self.VR3_G1, key=self.ipsec_password)
        time.sleep(30)


        self.step.genStep("############ Verifing IPSEC_VR3 on ECVA ############")

        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel="IPSEC_VR3")


        self.step.genStep("############ Configuring VTI31 on ECVA ############")

        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=self.vti_ip_appliance[1], ipsec_tunnel="IPSEC_VR3",
                                   vrf_name="Default",
                                   vti_interface="vti31", interface_type="wan", zone_name="Default")

        time.sleep(35)

        self.step.genStep("############ Verifing VTI31 on ECVA ############")

        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti31", ip_address=self.vti_ip_appliance[1])


        self.step.genStep("#############Configuring BGP on ECVA Default VRF ##########")

        data = {"asn": self.bgp_asn_no[0], 'rtr_id': self.bgp_router_id[0]}

        self.configbgp(self.sps[0],vrfname="Default", **data)


        self.step.genStep("#############Adding BGP Neighbor on ECVA Default VRF ##########")

        data = {"n_ip": self.vti_ip_vr[1], "lcl_interface": "vti31", "remote_as": 300}

        self.ConfigBGPNeighbour(self.sps[0], vrfname='Default', **data)

        self.step.genStep("############## Configuring BGP on VR3 ##############")

        self.configBGPVR(session=self.vrs[2]["vr_sess"], neighbor=self.vti_ip_appliance[1], asn=300,
                         from_interface='tunnel1',
                         via_loopback=False, remote_asn=int(self.bgp_asn_no[0]))

        # # Add static route to BGP Neighbor via Tunnel1

        self.step.genStep("########## Add static route to BGP Neighbor via Tunnel1 on VR3#############")

        # on VR1

        cmd_list = ["conf t",
                    "ip route " + self.vti_ip_nw[1] + (" 255.255.255.0 tunnel1"),
                    "end"]

        self.configVR(self.vrs[2]['vr_sess'], cmd_list)


        self.step.genStep("########## Add static route to BGP Neighbor in Default VRF via Tunnel1 on ECVA #############")

        self.add_route_vrf(sps=[self.sps[0]], prefix=self.vti_ip_vr[1]+"/32", nexthop=self.vti_ip_appliance[1],
                           interface="vti31", metric=50, dir="ANY", vrf="Default")


        self.step.genStep("############## Verifing BGP Status on Default VRF #############")

        time.sleep(100)

        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name='Default',
                               exp_state='Established'))

        self.flow_ips = [self.tb_params["tga3-eth1"],self.tb_params["tga2-eth1"]]
        self.sendallTraffic(src=self.traffic_src3,
                            dst=self.traffic_src2,src_type='tg', dst_type='tg')
        #src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],

        time.sleep(10)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_ips[0]
             }]

        expected_flow_details_1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': "IPSEC_VR3",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN1",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan3",
             }
        ]

        expected_flow_details_2 = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_ips[0]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN2",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan3",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "wan2",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': "IPSEC_VR1",
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], expected_flow_details=
            expected_flow_details, port='0', sp=self.sps[0], multiple_details=True))
        self.flow_count = 2
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], expected_flow_details=
            expected_flow_details_1, port='0', sp=self.sps[0], multiple_details=True))

        self.flow_index = 1
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], expected_flow_details=
            expected_flow_details_2, port='0', sp=self.sps[0], multiple_details=True))
        self.flow_count = 1
        self.flow_index = 0
        self.validate_ping_traffic()

    def tearDown(self):
        try:
            self.abortTraffic(only_source=True)
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti11")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name="IPSEC_VR1")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsessions[0].execute("no bgp segment Default neighbor %s" % self.vti_ip_vr[0])

    
    def deleteIpsecTunnelCLI(self, spsession, tunnel_name=""):
        spsession.execute("no interface tunnel %s" % tunnel_name)
        spsession.execute("wr m")




