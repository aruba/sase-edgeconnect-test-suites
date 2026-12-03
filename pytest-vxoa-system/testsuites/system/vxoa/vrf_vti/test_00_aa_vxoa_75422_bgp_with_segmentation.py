import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_00_aa_vxoa_75422_bgp_with_segmentation,
    pytest.mark.skip()
]
class Test00aaVxoa75422BgpWithSegmentation(SystemVxoaVRFVTITemp,TestCase):
    """
    Disabled as of now as VXOA-75422 is closed as WAD, we can enable once they fix it.
    : BGP sessions configured on the VTI interface are going down when segmentation is enabled.
    author: Jkumar
    """

    def test_00_aa_vxoa_75422_bgp_with_segmentation(self):

        self.delete_segments()

        self.disable_vrf()


        self.permitBGPinDefaultRouteMap(self.sps)


        #######################################################
        ######### ECVA  CONFIGURATION #########################
        #######################################################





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
        self.step.genStep("############## Enable VRF- and  Verifing BGP Status #############")
        self.enable_vrf()
        time.sleep(100)
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name='Default',
                                           exp_state='Established'))
        time.sleep(100)
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name='Default',
                                           exp_state='Established'))

    def tearDown(self):
        try:
            self.spsessions[0].execute('no bgp neighbor %s' % self.vti_ip_vr[1])
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti31")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name="IPSEC_VR3")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsessions[0].execute("no bgp segment Default neighbor %s" % self.vti_ip_vr[0])

    def deleteIpsecTunnelCLI(self, spsession, tunnel_name=""):
        spsession.execute("no interface tunnel %s" % tunnel_name)
        spsession.execute("wr m")


