import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_13_nonInternetTraffic_PassthroughIPSEC_NonDefaultSeg
]
class Test13nonInternetTrafficPassthroughIPSECNonDefaultSeg(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57567-
    author: Natasha
    configured pass thru Tunnle in IPSEC mode, create Route policy to use IPSEC PT tunnel
    Send Non-Internet traffic from TGA to TGB through
    Verify flow : Seg - non-Default
    Traffic Takes pass through IPSEC
    """
    def before(self):
        self.gmsrest.removeApplyOverlay()
        self.step.genStep("Update appliance (ecva and ecvb) segment to Red")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.flow_dst_ip1)
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.flow_dst_ip1)
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''
        for appliance in self.appliances:
            if 'ecva' in appliance['hostName']:
                self.nepks = appliance['id']
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS % self.nepks)
        count = len(list(output.keys()))
        self.tunnel = "ptTunnelUi_"+str(count)
        #self.createPtTunnel(mode="ipsec_ip", destination=self.drive_data['ecvc-wan0'][0],ipsec_enable=True)
        self.createPtTunnel(mode="ipsec_ip", destination=self.drive_data['ecvc-wan0'][0],
                            source=self.drive_data['ecva-wan0'][0], sp=self.sp1, ipsec_enable=True)
        self.createPtTunnel(mode="ipsec_ip", destination=self.drive_data['ecva-wan0'][0], source=self.drive_data['ecvc-wan0'][0], sp=self.sp3,ipsec_enable=True)
        self.step.genStep('Configure VRRP on appliance on spa and spb.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)



    def test_13_nonInternetTraffic_PassthroughIPSEC_NonDefaultSeg(self):
        self.before()
        self.addpolicyroute(passthrough_tunnel="Passthrough_MPLS1_wan0_"+self.tunnel.split('_')[-1])
        self.step.genStep("Fetch Seg Id for Red")
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.step.genStep("Re-set flows before sending Traffic")
        time.sleep(30)
        self.resetFlows()

        self.step.genStep("Send non-internet traffic from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             },
             {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_wan0_'+self.tunnel.split('_')[-1]
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))


    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.abortTraffic()

            self.deletePassthroughTunnel(self.tunnel)
            self.deletePassthroughTunnel(self.tunnel, sess=self.spsessions[2])
            self.spsessions[0].execute("no route-map map1 10")
            self.spsessions[2].execute("no route-map map1 10")
            self.step.genStep("Update appliance (ecva and ecvc) segment to Red")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            self.step.genStep("Reset DNAT rule")
            self.deleteIntersegment_DNAT(segment="Default")
            time.sleep(30)
            self.deleteIntersegment_DNAT(segment="Red")
            time.sleep(30)
            self.step.genStep("Reset FWZ rule")
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0],
                                       dst_zone=self.drive_data['all_zones'][0],
                                       src_segment="Red", dst_segment="Default", action="deny")
            time.sleep(30)
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0],
                                       dst_zone=self.drive_data['all_zones'][0],
                                       src_segment="Default", dst_segment="Red", action="deny")
            time.sleep(30)

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



