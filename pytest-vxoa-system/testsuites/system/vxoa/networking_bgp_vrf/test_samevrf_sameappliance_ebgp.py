import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_samevrf_sameappliance_ebgp,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_samevrf_sameappliance_ebgp(SystemVxoaBGPvrf, TestCase):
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
        self.bgp_config_red_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.bgp_config_red2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red2[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_red_learned_nw_appliance']
        b=self.drive_data['Bgp_red2_learned_nw_appliance']
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]

    def test_samevrf_sameappliance_ebgp(self):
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
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],vrf_name='Red',retry=20))
        self.step.genStep("Configure BGP on Appliance")
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r2],vrfname='Red',**self.bgp_config_red2_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_red2_vr,VR=self.vrs[self.vr_ix_r2])
        self.show_vr_config(self.vrs[self.vr_ix_r2])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red2[3]],appliance=self.spsessions[self.sp_ix_r2],vrf_name='Red',retry=20))
        self.step.genStep("Validate route learning and redistribution in appliance")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learning in VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
