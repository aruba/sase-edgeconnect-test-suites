import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_ebgp_Admindown_Disable,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_multivrf_ebgp_Admindown_Disable(SystemVxoaBGPvrf, TestCase):
    '''
    #Configure EBGP on both segment Default and Red
    #Validate route learning and redistribution on both VRF
    #Disable BGP in one vrf and validate route learning and redistribution
    #Enable BGP and validate route learning and redistribution
    #Admindown BGP in one vrf and validate route learning and redistribution
    #Adminup BGP and validate route learning and redistribution
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]

    def test_multivrf_ebgp_Admindown_Disable(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',20))
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=20))
        self.step.genStep("Validate route learning and redistribution in appliance")
        self.step.genStep("Validate route learning on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Red is not leaked to Default vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate route learning on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Default is not leaked to Red vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Validate route learning in VR")
        self.step.genStep("Validate appliance redistribute routes properly to VR on default VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        self.step.genStep("Validate appliance redistribute routes properly to VR on Red VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep("Ensure routes are not leaked to other VRF BGP peer(VR)")
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))
        #Disable BGP in VRF segment Red
        self.step.genStep("Disable BGP in vrf Red")
        self.bgp_config_red.update({'enable': 'false'})
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        time.sleep(45)
        assert_false(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',5))
        self.step.genStep("Verify routed after disabling BGP in vrf Red")
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr,1,1,))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))
        #Enable BGP in vrf Red and verify routes		
        self.step.genStep("Enable BGP in vrf Red")
        self.bgp_config_red.update({'enable': 'true'})
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.step.genStep("Validate route learning and redistribution in appliance after enabling BGP on VRF Red")
        self.step.genStep("Validate route learning on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Red is not leaked to Default vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate route learning on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Default is not leaked to Red vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Validate route learning in VR")
        self.step.genStep("Validate appliance redistribute routes properly to VR on default VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        self.step.genStep("Validate appliance redistribute routes properly to VR on Red VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep("Ensure routes are not leadked to other VRF BGP peer(VR)")
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))
        #Admindown BGP in vrf red and verify routes
        self.step.genStep("Admindown BGP in vrf red")
        self.bgp_config_red_neigh1.update({'enable': 'false'})
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Admin Down',10))
        self.step.genStep("Verify routed after admin down  BGP in vrf Red")
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr,1,1,))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))
        #Adminup BGP in vrf red and verify routes
        self.step.genStep("Admin up BGP in vrf red")
        self.bgp_config_red_neigh1.update({'enable': 'true'})
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.step.genStep("Validate route learning and redistribution in appliance after Admin UP BGP on VRF Red")
        self.step.genStep("Validate route learning on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Red is not leaked to Default vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate route learning on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning through sub share on vrf Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Ensure routes on vrf Default is not leaked to Red vrf")
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Validate route learning in VR")
        self.step.genStep("Validate appliance redistribute routes properly to VR on default VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        self.step.genStep("Validate appliance redistribute routes properly to VR on Red VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep("Ensure routes are not leadked to other VRF BGP peer(VR)")
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')


