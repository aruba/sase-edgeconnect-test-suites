import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_vrf_vti_setup
]
class TestVRFVTISetup(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-57704: Setup for vrf vti test cases.VRF,VTI,IPSEC,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_aa_vrf_vti_setup(self):

        self.update_deployment_profile_vrf(label_update=True, sp=self.sps[0])

        self.update_deployment_profile_vrf(label_update=True, sp=self.sps[1])

        self.createBIO()

        self.applyBIO()

        self.delete_segments()

        self.disable_vrf()
        self.enable_vrf()

        ##Non-Default
        self.add_segments(self.Non_Def_vrf_names)

        self.enableSubnetSharing_vrf(self.sps,vrf="all")

        self.permitBGPinDefaultRouteMap(self.sps)


        #######################################################
        ######### ECVA  CONFIGURATION #########################
        #######################################################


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
                                   vrf_name=self.Non_Def_vrf_names[0],
                                   vti_interface="vti11", interface_type="wan", zone_name="Default")

        time.sleep(25)

        self.step.genStep("######### Verifing VTI11 on ECVA #########")
        self.step.genStep("")

        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti11", ip_address=self.vti_ip_appliance[0])


        self.step.genStep("#############Configuring BGP on ECVA Red VRF ##########")

        #Add BGP Neighbors on ECVA

        data = {"asn": self.bgp_asn_no[1], 'rtr_id': self.bgp_router_id[1]}

        self.configbgp(self.sps[0], vrfname=self.Non_Def_vrf_names[0], **data)


        self.step.genStep("#############Adding BGP Neighbor on ECVA Red VRF ##########")

        data = {"n_ip": self.vti_ip_vr[0], "lcl_interface": "vti11", "remote_as": 100}

        self.ConfigBGPNeighbour(self.sps[0], vrfname=self.Non_Def_vrf_names[0], **data)


        self.step.genStep("############## Configuring BGP on VR1 ##############")


        self.configBGPVR(session=self.vrs[0]["vr_sess"], neighbor=self.vti_ip_appliance[0], asn=100, from_interface='tunnel1',
                                        via_loopback=False, remote_asn=int(self.bgp_asn_no[1]))


        # # Add static route to BGP Neighbor via Tunnel1

        self.step.genStep("########## Add static route to BGP Neighbor via Tunnel1 on VR1#############")

        #on VR1

        cmd_list = ["conf t",
                    "ip route "+self.vti_ip_nw[0]+(" 255.255.255.0 tunnel1"),
                    "end"]

        self.configVR(self.vrs[0]['vr_sess'],cmd_list)

        self.step.genStep("########## Add static route to BGP Neighbor in Red VRF via Tunnel1 on ECVA #############")

        self.add_route_vrf(sps=[self.sps[0]], prefix=self.vti_ip_vr[0]+"/32", nexthop=self.vti_ip_appliance[0],
                           interface="vti11", metric=50, dir="ANY", vrf=self.Non_Def_vrf_names[0])

        self.step.genStep("############## Verifing BGP Status on Red VRF #############")

        time.sleep(100)

        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[0], appliance=self.spsessions[0],
                               vrf_name=self.Non_Def_vrf_names[0],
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

        self.configbgp(self.sps[0], vrfname="Default", **data)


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



        ###################################################
        ######### ECVB  CONFIGURATION ######################
        ###################################################


        self.step.genStep("############ Configuring IPSEC_VR4 on VR4 ############")

        #Establish IPSEC_VR4
        self.configCryptoVR(self.vrs[3]['vr_sess'], self.VR4_G1, self.ecvb_lan2, self.ipsec_password, self.appliances[1])
        self.configIpsecTunnelVR(self.vrs[3]['vr_sess'], 'tunnel1', self.vti_ip_vr[2],self.VR4_G1, self.ecvb_lan2)


        self.step.genStep("############ Configuring IPSEC_VR4 on ECVB ############")

        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="IPSEC_VR4", s_ip=self.ecvb_lan2,
                                d_ip=self.VR4_G1, key=self.ipsec_password)

        self.step.genStep("############ Verifying IPSEC_VR4 on ECVB ############")

        time.sleep(25)

        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="IPSEC_VR4")

        self.step.genStep("############ Configuring VTI41 on ECVB ############")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=self.vti_ip_appliance[2], ipsec_tunnel="IPSEC_VR4",
                                  vti_interface="vti41", interface_type="lan", zone_name="Default",vrf_name=self.Non_Def_vrf_names[0])


        self.step.genStep("############ Verifying VTI41 on ECVB ############")


        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti41", ip_address=self.vti_ip_appliance[2])

        self.step.genStep("Configuring BGP on ECVB on Red VRF")

        #Configuring BGP on ECVB on Red VRF

        data = {"asn": self.bgp_asn_no[2],'rtr_id':self.bgp_router_id[2]}

        self.configbgp(self.sps[1], vrfname=self.Non_Def_vrf_names[0], **data)

        # # Adding BGP Neighbor on ECVB on Red VRF


        self.step.genStep("Adding BGP Neighbor on ECVB on Red VRF")

        datadict = {"n_ip":self.vti_ip_vr[2], "lcl_interface":"vti41", "remote_as":400}
        self.ConfigBGPNeighbour(self.sps[1], vrfname=self.Non_Def_vrf_names[0],**datadict)

        self.step.genStep("Adding BGP Neighbor on VR4 ")


        self.configBGPVR(session=self.vrs[3]["vr_sess"], neighbor=self.vti_ip_appliance[2], asn=400, from_interface='tunnel1',
                         remote_asn=int(self.bgp_asn_no[2]),via_loopback=False)

        self.step.genStep("################# Add static route to BGP Neighbor via vti41 on ECVB ###################")

        # on VR4

        cmd_list = ["conf t",
                    "ip route "+self.vti_ip_nw[2]+(" 255.255.255.0 tunnel1"),
                    "end"]

        self.configVR(self.vrs[3]['vr_sess'], cmd_list)

        self.step.genStep("################# Add static route to BGP Neighbor via vti41 on ECVB ###################")

        self.add_route_vrf(sps=[self.sps[1]], prefix=self.vti_ip_vr[2]+"/32", nexthop=self.vti_ip_appliance[2],
                           interface="vti41", metric=50, dir="ANY", vrf=self.Non_Def_vrf_names[0])

        self.step.genStep("Verifying BGP Status on ECVB on Red VRF")

        time.sleep(100)


        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[2], appliance=self.spsessions[1], vrf_name=self.Non_Def_vrf_names[0],
                               exp_state='Established'))



        # Establish IPSEC+VR6

        # Add Static Route on ecvb For <redacted-ip>/24 IPSEC REachability

        self.step.genStep(("########### Add Static Route on ecvb For " + lab_credentials.get('ip_1864') + "/24 IPSEC REachability#############"))

        subnet = self.vti_subnet[1]
        nh = self.VR5_G1
        self.spsessions[1].execute('subnet %s nexthop %s' % (subnet, nh))

        # Add Static route on VR6 for <redacted-ip>/24 IPSEC Reachability

        self.step.genStep(("########### Add Static route on VR6 for " + lab_credentials.get('ip_1862') + "/24 IPSEC Reachability ##############"))

        nh = self.VR5_G2
        nw = self.ecvb_lan3

        cmd_list = ["conf t",
                    "ip route " + nw + (" 255.255.255.255 ") + nh,
                    "end"]

        self.configVR(self.vrs[3]['vr_sess'], cmd_list)

        self.step.genStep("############ Configuring IPSEC_VR6 on VR6 ############")

        self.configCryptoVR(self.vrs[5]['vr_sess'],self.VR6_G1,self.ecvb_lan3,self.ipsec_password,self.appliances[1])
        self.configIpsecTunnelVR(self.vrs[5]['vr_sess'],'tunnel1',self.vti_ip_vr[3],self.VR6_G1,self.ecvb_lan3)

        self.step.genStep("############ Configuring IPSEC_VR6 on ECVB ############")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="IPSEC_VR6", s_ip=self.ecvb_lan3,
                                  d_ip=self.VR6_G1, key=self.ipsec_password)

        time.sleep(50)

        self.step.genStep("############ Verifying IPSEC_VR6 on ECVB ############")

        self.verifyIpsecTunnelUp(self.spsessions[1],tunnel="IPSEC_VR6")

        self.step.genStep("############ Configuring VTI61 on ECVB ############")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=self.vti_ip_appliance[3], ipsec_tunnel="IPSEC_VR6",
                                   vti_interface="vti61", interface_type="lan", zone_name ="Default",vrf_name=self.Non_Def_vrf_names[1])

        time.sleep(35)


        self.step.genStep("############ Verifying VTI61 on ECVB ############")

        self.verifyVTIInterface(self.spsessions[1],vti_interface="vti61",ip_address=self.vti_ip_appliance[3])

        #Configuring BGP on ECVB on Blue VRF

        self.step.genStep("############ Configuring BGP on ECVB in Blue VRF ############")

        data = {"asn": self.bgp_asn_no[3], 'rtr_id': self.bgp_router_id[3]}

        self.configbgp(self.sps[1], vrfname=self.Non_Def_vrf_names[1], **data)

        self.step.genStep("############ Adding BGP Neighbor on VR6 ############")


        #Adding BGP Neighbor on VR6

        self.configBGPVR(session=self.vrs[5]["vr_sess"], neighbor=self.vti_ip_appliance[3], asn=600,
                              from_interface='tunnel1',
                              remote_asn = int(self.bgp_asn_no[3]), via_loopback = False)

        self.step.genStep("############ Adding BGP Neighbor on ECVB on Blue VRF ############")


        # Adding BGP Neighbor on ECVB on Blue VRF

        datadict = {"n_ip": self.vti_ip_vr[3], "lcl_interface": "vti61", "remote_as":600}
        self.ConfigBGPNeighbour(self.sps[1], vrfname=self.Non_Def_vrf_names[1], **datadict)

        self.step.genStep("############## Add static route to BGP Neighbor via Tunnel1 on VR6 ############## ")

        # on VR6

        cmd_list = ["conf t",
                     ("ip route " + lab_credentials.get('ip_3054') + " 255.255.255.0 tunnel1"),
                     "end"]

        self.configVR(self.vrs[5]['vr_sess'], cmd_list)

        self.step.genStep("############## Add static route to BGP Neighbor via vti61 on ECVB ############## ")

        self.add_route_vrf(sps=[self.sps[1]], prefix=self.vti_ip_vr[3]+"/32", nexthop=self.vti_ip_appliance[3], interface="vti61", metric=50, dir="ANY",vrf=self.Non_Def_vrf_names[1])

        self.step.genStep("Verifying BGP Status on ECVB on VRF Default")
        time.sleep(100)

        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[3], appliance=self.spsessions[1], vrf_name=self.Non_Def_vrf_names[1],
                               exp_state='Established'))

