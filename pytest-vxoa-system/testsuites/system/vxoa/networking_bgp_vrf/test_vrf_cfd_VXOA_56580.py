import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_cfd_VXOA_56580,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2,
    pytest.mark.bgp_cfd
]
class test_vrf_cfd_VXOA_56580(SystemVxoaBGPvrf, TestCase):
    '''
    This testcases validate the fix VXOA-56580
    Steps:
        #Configure eBGP session between SP2 and VR5 on Red Vrf
        #Configure eBGP session between SP2 and VR6 on Red vrf
        #Add default route on both VR
        #Configure VR5 to distribute default route with AS path attribute:200,600
        #Configure VR6 to distribute default route with AS path attribute:400,700,800
        #Ensure appliance use best default routei(from VR5) and subshares the same.
        #Remove default route on VR5 and ensure appliance now use default route from VR6 and subshare the same
        #Validate route learning and redistribution by appliance and VR
        #Re add default route on VR5 and repeat above 3 steps
        #Repeat above 4 steps for 6 times and ensure appliance learns route properly and redistribute over SDWAN fabric.
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d=int(self.bgp_default[0])
        self.bgp_red=self.drive_data['Bgp_red']
        self.bgp_red2=self.drive_data['Bgp_red2']
        self.sp_ix_r=int(self.bgp_red[0])
        self.sp_ix_r2=int(self.bgp_red2[0])
        self.vr_ix_r=int(self.bgp_red[1])
        self.vr_ix_r2=int(self.bgp_red2[1])
        self.bgp_config_red={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_red_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_red2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red2[3]]}
        self.bgp_config_red_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ('network 0.0.0.0'), 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red[2]]), 'neighbor {} route-map red1 out'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.bgp_config_red2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected',  ('network 0.0.0.0'),'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red2[2]]), 'neighbor {} route-map red2 out'.format(self.tb_params[self.bgp_red2[2]]), 'exit', 'exit']
        self.bgp_config_red_vr_rtmap =['route-map red1 permit 10', 'match source-protocol static', 'set as-path prepend 600', 'exit']
        self.bgp_config_red2_vr_rtmap =['route-map red2 permit 10', 'match source-protocol static', 'set as-path prepend 700 800', 'exit']
        a=self.drive_data['Bgp_red_learned_nw_appliance']
        b=self.drive_data['Bgp_red2_learned_nw_appliance']
        c=self.drive_data['Bgp_default_gateway']
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.Bgp_default_gateway='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.1'
        self.default_route=[('ip route 0.0.0.0 0.0.0.0 {}').format(self.Bgp_default_gateway), 'exit']
        self.default_route_unconfig=[('no ip route 0.0.0.0 0.0.0.0 {}').format(self.Bgp_default_gateway), 'exit']
        self.clear_route_map_r1=['no route-map red1', 'exit']
        self.clear_route_map_r2=['no route-map red2', 'exit']

    def test_vrf_cfd_VXOA_56580(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep("Configure default route on VR. Peer1")
        self.ConfigVR(self.default_route,VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Configure BGP on Appliance. Peer1")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure route-map on VR. Peer1")
        self.ConfigVR(self.bgp_config_red_vr_rtmap,VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Configure BGP on VR. Peer1")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status. Peer1")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],vrf_name='Red',retry=20))
        self.step.genStep("Configure BGP on Appliance. Peer2")
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r2],vrfname='Red',**self.bgp_config_red2_neigh1)
        self.step.genStep("Configure default route on VR. Peer2")
        self.ConfigVR(self.default_route,VR=self.vrs[self.vr_ix_r2])
        self.step.genStep("Configure route-map on VR. Peer2")
        self.ConfigVR(self.bgp_config_red2_vr_rtmap,VR=self.vrs[self.vr_ix_r2])
        self.step.genStep("Configure BGP on VR. Peer2")
        self.ConfigVR(self.bgp_config_red2_vr,VR=self.vrs[self.vr_ix_r2])
        self.show_vr_config(self.vrs[self.vr_ix_r2])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red2[3]],appliance=self.spsessions[self.sp_ix_r2],vrf_name='Red',retry=20))
        self.step.genStep("Flap default route learned from eBGP peer and ensure default route is always subnet shared")
        flap=6
        while flap > 0:
            self.step.genStep("Verify whether appliance uses best defaut route. Best one is from peer1")
            assert_true(self.verify_routes(self.sps[self.sp_ix_r],('0.0.0.0/0'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '200,600'}))
            self.step.genStep("Verify best default route is subnet shared")
            assert_true(self.verify_routes(self.sps[self.sp_ix_d],('0.0.0.0/0'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '100,200,600'}))
            self.step.genStep("Remove default route from peer1 and check appliance install routes from peer2")
            self.ConfigVR(self.default_route_unconfig,VR=self.vrs[self.vr_ix_r])
            assert_true(self.verify_routes(self.sps[self.sp_ix_r],('0.0.0.0/0'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '400,700,800'}))
            self.step.genStep("Verify best default route is subnet shared")
            assert_true(self.verify_routes(self.sps[self.sp_ix_d],('0.0.0.0/0'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '100,400,700,800'}))
            self.step.genStep("Verify appliance learns route from both eBGP peers")
            assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
            assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
            self.step.genStep("Verify appliance subnet shares route learned from both eBGP peers")
            assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
            assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
            self.step.genStep("Validate route learned by both eBGP peers")
            assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
            assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))
            flap = flap -1
            if flap > 0:
                self.step.genStep("Wait for 10 Sec and flap default route learned from eBGP peer")
                time.sleep(10)
                self.step.genStep("Add default route in peer1")
                self.ConfigVR(self.default_route,VR=self.vrs[self.vr_ix_r])


    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
        self.ConfigVR(self.clear_route_map_r1,VR=self.vrs[self.vr_ix_r])
        self.ConfigVR(self.clear_route_map_r2,VR=self.vrs[self.vr_ix_r2])
        self.ConfigVR(self.default_route_unconfig,VR=self.vrs[self.vr_ix_r])
        self.ConfigVR(self.default_route_unconfig,VR=self.vrs[self.vr_ix_r2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
